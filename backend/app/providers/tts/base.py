from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path

from app.core.plan_schema import WordTimestamp


@dataclass
class TtsResult:
    audio_path: Path
    subtitles_path: Path | None
    duration_seconds: float
    word_timestamps: list[WordTimestamp]


class TtsProvider(ABC):
    name: str

    @abstractmethod
    def is_available(self) -> bool:
        raise NotImplementedError

    @abstractmethod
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
        raise NotImplementedError

