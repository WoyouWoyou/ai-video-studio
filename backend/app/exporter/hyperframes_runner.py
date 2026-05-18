from __future__ import annotations

import asyncio
import os
import re
import shlex
import shutil
import subprocess
from pathlib import Path
from typing import Callable

from app.core.errors import RenderError
from app.settings import AppSettings


class HyperframesRunner:
    def __init__(self, settings: AppSettings) -> None:
        self.settings = settings
        self.bin_cmd = self._resolve_bin_cmd()
        self.cwd = self._resolve_cwd()

    def is_available(self) -> bool:
        return not self.missing_dependencies()

    def missing_dependencies(self) -> list[str]:
        missing: list[str] = []
        if shutil.which("ffmpeg") is None:
            missing.append("ffmpeg")
        if self.settings.hyperframes_bin.strip():
            cmd = shlex.split(self.settings.hyperframes_bin)
            executable = cmd[0] if cmd else ""
            if not executable or shutil.which(executable) is None:
                missing.append(executable or "HYPERFRAMES_BIN")
            return missing
        if self.settings.resolved_hyperframes_repo_dir.exists() and shutil.which("bun") is not None:
            return missing
        if shutil.which("node") is None:
            missing.append("node")
        if shutil.which("npx") is None:
            missing.append("npx")
        return missing

    def dependency_message(self) -> str:
        missing = self.missing_dependencies()
        if not missing:
            return "HyperFrames dependencies are available"
        return "HyperFrames dependencies are not available: missing " + ", ".join(missing)

    async def render(self, export_dir: Path, output_mp4: Path, fps: int = 30, quality: str = "standard", on_progress: Callable[[int, str], None] | None = None) -> Path:
        output_mp4.parent.mkdir(parents=True, exist_ok=True)
        cmd = self.bin_cmd + ["render", str(export_dir), "--output", str(output_mp4), "--fps", str(fps), "--quality", quality, "--format", "mp4"]
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=str(self.cwd) if self.cwd else None,
            env=self._render_env(),
        )
        stderr_parts: list[str] = []
        assert proc.stdout is not None
        while True:
            line = await proc.stdout.readline()
            if not line:
                break
            text = line.decode("utf-8", "replace").rstrip()
            progress = _parse_progress(text)
            if on_progress:
                on_progress(progress, text)
            if output_mp4.exists() and ("Render complete" in text or "completed" in text):
                proc.terminate()
                try:
                    await asyncio.wait_for(proc.wait(), timeout=3)
                except asyncio.TimeoutError:
                    proc.kill()
                    await proc.wait()
                return output_mp4
        stderr = await proc.stderr.read() if proc.stderr else b""
        if stderr:
            stderr_parts.append(stderr.decode("utf-8", "replace"))
        code = await proc.wait()
        if code != 0:
            raise RenderError("HyperFrames render failed", "\n".join(stderr_parts))
        return output_mp4

    def _resolve_bin_cmd(self) -> list[str]:
        if self.settings.hyperframes_bin.strip():
            return shlex.split(self.settings.hyperframes_bin)
        if self.settings.resolved_hyperframes_repo_dir.exists() and shutil.which("bun"):
            return ["bun", "run", "--filter", "@hyperframes/cli", "dev"]
        return ["npx", "hyperframes"]

    def _resolve_cwd(self) -> Path | None:
        if self.settings.hyperframes_bin.strip():
            return None
        if self.settings.resolved_hyperframes_repo_dir.exists() and shutil.which("bun"):
            return self.settings.resolved_hyperframes_repo_dir
        return None

    def _render_env(self) -> dict[str, str]:
        env = os.environ.copy()
        # Desktop shells can inherit experimental producer flags. Streaming
        # encode is fast, but iframe/screenshot compositions are more reliable
        # through the classic capture-then-encode path.
        env["PRODUCER_ENABLE_STREAMING_ENCODE"] = "false"
        return env


def _parse_progress(text: str) -> int:
    match = re.search(r"(\d{1,3})%", text)
    if match:
        return max(0, min(100, int(match.group(1))))
    return 0
