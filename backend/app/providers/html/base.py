from __future__ import annotations

from abc import ABC, abstractmethod

from app.core.plan_schema import GlobalSettings, Scene


class HtmlTemplate(ABC):
    name: str

    @abstractmethod
    def render(self, scene: Scene, settings: GlobalSettings, export_mode: bool = False) -> str:
        raise NotImplementedError

