from app.providers.html.base import HtmlTemplate
from app.providers.html.templates import bullets, comparison, cover, cta, image_bg, three_column, timeline, web_chapter


class FunctionTemplate(HtmlTemplate):
    def __init__(self, name: str, fn) -> None:
        self.name = name
        self.fn = fn

    def render(self, scene, settings, export_mode: bool = False) -> str:
        return self.fn(scene, settings, export_mode)


class HtmlRegistry:
    def __init__(self) -> None:
        self.templates = {
            "cover": FunctionTemplate("cover", cover.render),
            "bullets": FunctionTemplate("bullets", bullets.render),
            "timeline": FunctionTemplate("timeline", timeline.render),
            "comparison": FunctionTemplate("comparison", comparison.render),
            "three-column": FunctionTemplate("three-column", three_column.render),
            "cta": FunctionTemplate("cta", cta.render),
            "web-chapter": FunctionTemplate("web-chapter", web_chapter.render),
            "image_bg": FunctionTemplate("image_bg", image_bg.render),
        }

    def get(self, name: str) -> HtmlTemplate:
        return self.templates[name]

    def statuses(self) -> list[dict]:
        return [{"kind": "html", "name": name, "available": True, "requires_env": []} for name in self.templates]
