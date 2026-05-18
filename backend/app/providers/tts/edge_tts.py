from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from app.core.word_timestamps import parse_edge_subtitles
from app.providers.tts.base import TtsProvider, TtsResult


class EdgeTtsProvider(TtsProvider):
    name = "edge-tts"

    def __init__(self, scripts_dir: Path) -> None:
        self.scripts_dir = scripts_dir
        self.script_path = scripts_dir / "tts-converter.js"

    def is_available(self) -> bool:
        return shutil.which("node") is not None and self.script_path.exists()

    def synthesize(
        self,
        text: str,
        output_path: Path,
        voice: str,
        rate: str,
        pitch: str,
        volume: str,
        save_subtitles_path: Path | None = None,
    ) -> TtsResult:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        if save_subtitles_path:
            save_subtitles_path.parent.mkdir(parents=True, exist_ok=True)
        if not (self.scripts_dir / "node_modules").exists():
            subprocess.run(["npm", "install"], cwd=self.scripts_dir, check=True)
        cmd = [
            "node",
            str(self.script_path),
            text,
            "--voice",
            voice,
            "--rate",
            _normalize_prosody(rate),
            "--pitch",
            _normalize_prosody(pitch),
            "--volume",
            _normalize_prosody(volume),
            "--output",
            str(output_path),
        ]
        if save_subtitles_path:
            cmd.append("--save-subtitles")
        proc = subprocess.run(cmd, cwd=self.scripts_dir, text=True, capture_output=True)
        if proc.returncode != 0:
            raise RuntimeError(proc.stderr or proc.stdout or "edge-tts failed")
        generated_subtitles = Path(f"{output_path}.json")
        if save_subtitles_path and generated_subtitles.exists():
            if generated_subtitles != save_subtitles_path:
                shutil.copy2(generated_subtitles, save_subtitles_path)
        return TtsResult(
            audio_path=output_path,
            subtitles_path=save_subtitles_path if save_subtitles_path and save_subtitles_path.exists() else None,
            duration_seconds=_probe_duration(output_path),
            word_timestamps=parse_edge_subtitles(save_subtitles_path) if save_subtitles_path else [],
        )


def _probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return round(float(out), 3)


def _normalize_prosody(value: str) -> str:
    if not value or value in {"+0Hz", "0Hz", "+0"}:
        return "default"
    return value
