from __future__ import annotations

import shutil
import subprocess
import importlib.util
import asyncio
import json
from pathlib import Path
from subprocess import CalledProcessError

from app.core.word_timestamps import parse_edge_subtitles
from app.providers.tts.base import TtsProvider, TtsResult


class EdgeTtsProvider(TtsProvider):
    name = "edge-tts"

    def __init__(self, scripts_dir: Path) -> None:
        self.scripts_dir = scripts_dir
        self.script_path = scripts_dir / "tts-converter.js"

    def is_available(self) -> bool:
        return self._node_is_available() or self._python_edge_tts_is_available()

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
        if self._node_is_available():
            return self._synthesize_with_node(text, output_path, voice, rate, pitch, volume, save_subtitles_path)
        if self._python_edge_tts_is_available():
            return self._synthesize_with_python(text, output_path, voice, rate, pitch, volume, save_subtitles_path)
        raise RuntimeError("edge-tts is not available. Install Node scripts or the Python edge-tts package.")

    def _node_is_available(self) -> bool:
        return shutil.which("node") is not None and self.script_path.exists()

    def _python_edge_tts_is_available(self) -> bool:
        return importlib.util.find_spec("edge_tts") is not None

    def _synthesize_with_node(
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
        word_timestamps = parse_edge_subtitles(save_subtitles_path) if save_subtitles_path else []
        return TtsResult(
            audio_path=output_path,
            subtitles_path=save_subtitles_path if save_subtitles_path and save_subtitles_path.exists() else None,
            duration_seconds=_probe_duration(output_path, word_timestamps, text),
            word_timestamps=word_timestamps,
        )

    def _synthesize_with_python(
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
        asyncio.run(_python_edge_tts(text, output_path, voice, rate, pitch, volume, save_subtitles_path))
        word_timestamps = parse_edge_subtitles(save_subtitles_path) if save_subtitles_path else []
        return TtsResult(
            audio_path=output_path,
            subtitles_path=save_subtitles_path if save_subtitles_path and save_subtitles_path.exists() else None,
            duration_seconds=_probe_duration(output_path, word_timestamps, text),
            word_timestamps=word_timestamps,
        )


def _probe_duration(path: Path, word_timestamps=None, text: str = "") -> float:
    try:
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
    except (FileNotFoundError, CalledProcessError, ValueError):
        if word_timestamps:
            return round(max(item.end for item in word_timestamps), 3)
        # Finder-launched desktop apps may not inherit Homebrew's ffprobe path.
        return round(max(1.0, len(text.strip()) / 4.2), 3)


def _normalize_prosody(value: str) -> str:
    if not value or value in {"+0Hz", "0Hz", "+0"}:
        return "default"
    return value


async def _python_edge_tts(
    text: str,
    output_path: Path,
    voice: str,
    rate: str,
    pitch: str,
    volume: str,
    save_subtitles_path: Path | None,
) -> None:
    import edge_tts

    communicate = edge_tts.Communicate(
        text,
        voice,
        rate=_normalize_python_rate(rate),
        pitch=_normalize_python_pitch(pitch),
        volume=_normalize_python_volume(volume),
        boundary="WordBoundary",
    )
    word_events: list[dict] = []
    with output_path.open("wb") as audio_file:
        async for message in communicate.stream():
            if message["type"] == "audio":
                audio_file.write(message["data"])
            elif message["type"] == "WordBoundary":
                word_events.append(
                    {
                        "text": message.get("text", ""),
                        "offset": message.get("offset", 0),
                        "duration": message.get("duration", 0),
                    }
                )
    if save_subtitles_path:
        save_subtitles_path.write_text(json.dumps(word_events, ensure_ascii=False, indent=2), encoding="utf-8")


def _normalize_python_rate(value: str) -> str:
    if not value or value == "default":
        return "+0%"
    return value


def _normalize_python_pitch(value: str) -> str:
    if not value or value == "default":
        return "+0Hz"
    return value


def _normalize_python_volume(value: str) -> str:
    if not value or value == "default":
        return "+0%"
    return value
