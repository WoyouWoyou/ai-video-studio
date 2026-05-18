from __future__ import annotations

from typing import Any

from app.providers.html.ai_html import HTML_PPT_ANIMATIONS, HTML_PPT_LAYOUTS, HTML_PPT_THEMES


class CapabilityRegistry:
    def __init__(self, tts, images, html, ai_html, ai_script) -> None:
        self.tts = tts
        self.images = images
        self.html = html
        self.ai_html = ai_html
        self.ai_script = ai_script

    def statuses(self) -> list[dict[str, Any]]:
        return (
            self.tts.statuses()
            + self.images.statuses()
            + self.html.statuses()
            + [
                {
                    "kind": "html-ai",
                    "name": "html-ppt-ai",
                    "available": self.ai_html.is_available(),
                    "requires_env": ["AI_HTML_API_KEY"],
                    "themes": HTML_PPT_THEMES,
                    "layouts": HTML_PPT_LAYOUTS,
                    "animations": HTML_PPT_ANIMATIONS,
                },
                {
                    "kind": "script-ai",
                    "name": "AI script splitter",
                    "available": self.ai_script.is_available(),
                    "requires_env": ["AI_HTML_API_KEY"],
                },
            ]
        )
