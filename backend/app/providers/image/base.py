from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import ClassVar


@dataclass
class GenerationResult:
    output_path: Path
    model: str
    seed: int | None = None


class ImageProvider(ABC):
    name: ClassVar[str]
    requires_env: ClassVar[list[str]] = []

    @abstractmethod
    def is_available(self) -> bool:
        raise NotImplementedError

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        output_path: Path,
        aspect_ratio: str,
        resolution: str,
        reference_images: list[Path] | None = None,
        seed: int | None = None,
        model: str | None = None,
    ) -> GenerationResult:
        raise NotImplementedError
