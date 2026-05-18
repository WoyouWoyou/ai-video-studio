from __future__ import annotations

import json
import re
import shutil
from html import escape
from pathlib import Path

from app.core.plan_schema import Plan, Scene
from app.providers.html.common_css import common_css, inject_common_assets
from app.providers.html.registry import HtmlRegistry
from app.providers.html.templates.common import render_subtitles


class V11Bridge:
    def __init__(self, html_registry: HtmlRegistry) -> None:
        self.html_registry = html_registry
        self._source_project_dir: Path | None = None

    def materialize_export_project(self, plan: Plan, source_project_dir: Path, export_dir: Path) -> Path:
        self._source_project_dir = source_project_dir
        if export_dir.exists():
            shutil.rmtree(export_dir)
        (export_dir / "scenes").mkdir(parents=True)
        (export_dir / "assets" / "html").mkdir(parents=True)
        (export_dir / "assets" / "html" / "common.css").write_text(common_css(plan.global_settings), encoding="utf-8")
        for scene in plan.scenes:
            self._copy_scene_assets(scene, source_project_dir, export_dir)
            html = self._build_scene_html(scene, plan)
            (export_dir / "scenes" / f"{scene.scene_id}.html").write_text(html, encoding="utf-8")
        (export_dir / "index.html").write_text(self._build_index_html(plan), encoding="utf-8")
        (export_dir / "plan.v11.json").write_text(plan.model_dump_json(indent=2), encoding="utf-8")
        return export_dir

    def _build_scene_html(self, scene: Scene, plan: Plan) -> str:
        if (
            self._source_project_dir
            and scene.background.type == "html"
            and scene.background.html
            and scene.background.html.rendered_html_path
        ):
            rendered = self._source_project_dir / scene.background.html.rendered_html_path
            if rendered.exists():
                html = inject_common_assets(rendered.read_text(encoding="utf-8"), plan.global_settings, export_mode=True)
                html = inject_export_visual_timeline(html, scene)
                return inject_export_subtitles(html, scene)
        if scene.background.type == "image":
            template = self.html_registry.get("image_bg")
        else:
            layout = scene.background.html.layout if scene.background.html else "cover"
            template = self.html_registry.get(layout)
        html = inject_common_assets(template.render(scene, plan.global_settings, export_mode=True), plan.global_settings, export_mode=True)
        html = inject_export_visual_timeline(html, scene)
        return inject_export_subtitles(html, scene)

    def _copy_scene_assets(self, scene: Scene, source_project_dir: Path, export_dir: Path) -> None:
        rels = []
        if scene.audio.asset_path:
            rels.append(scene.audio.asset_path)
        if scene.background.image and scene.background.image.asset_path:
            rels.append(scene.background.image.asset_path)
        for rel in rels:
            src = source_project_dir / rel
            dest = export_dir / rel
            if src.exists():
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dest)

    def _build_index_html(self, plan: Plan) -> str:
        scenes = []
        audio = []
        for index, scene in enumerate(plan.scenes, start=1):
            start = scene.scene_start_seconds or 0
            duration = scene.scene_duration_seconds or 3
            safe_scene_id = safe_dom_id(scene.scene_id)
            scenes.append(
                f'<iframe id="scene-frame-{index}-{safe_scene_id}" class="clip scene-frame" src="scenes/{escape(scene.scene_id, quote=True)}.html" data-start="{start}" data-duration="{duration}" data-track-index="1"></iframe>'
            )
            if scene.audio.asset_path:
                audio.append(
                    f'<audio id="scene-audio-{index}-{safe_scene_id}" class="clip" src="{escape(scene.audio.asset_path, quote=True)}" data-start="{start}" data-duration="{duration}" data-track-index="9"></audio>'
                )
        settings = plan.global_settings
        total_duration = float(settings.total_duration_seconds or sum((scene.scene_duration_seconds or 3) for scene in plan.scenes) or 3)
        return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
  <style>
    html,body{{margin:0;width:100%;height:100%;overflow:hidden;background:#000;}}
    .composition{{position:relative;width:{settings.resolution.width}px;height:{settings.resolution.height}px;overflow:hidden;background:#000;}}
    .scene-frame{{position:absolute;inset:0;width:100%;height:100%;border:0;}}
  </style>
</head>
<body>
  <main class="composition" data-composition-id="{settings.composition_id}" data-start="0" data-width="{settings.resolution.width}" data-height="{settings.resolution.height}" data-duration="{total_duration}">
    {''.join(scenes)}
    {''.join(audio)}
  </main>
  <script>
    window.__timelines = window.__timelines || {{}};
    const rootTimeline = gsap.timeline({{ paused: true, onUpdate: syncSceneIframes }});
    rootTimeline.to({{}}, {{ duration: {total_duration}, ease: "none" }}, 0);
    window.__timelines["{settings.composition_id}"] = rootTimeline;

    function syncSceneIframes() {{
      const time = rootTimeline.time();
      document.querySelectorAll("iframe.scene-frame[data-start][data-duration]").forEach((frame) => {{
        const start = Number(frame.dataset.start || 0);
        const duration = Number(frame.dataset.duration || 0);
        const localTime = Math.max(0, Math.min(duration, time - start));
        frame.contentWindow?.postMessage({{ type: "studio:set-time", time: localTime }}, "*");
      }});
    }}

    document.querySelectorAll("iframe.scene-frame").forEach((frame) => {{
      frame.addEventListener("load", syncSceneIframes);
    }});
    syncSceneIframes();
  </script>
</body>
</html>"""


def safe_dom_id(value: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "-", value).strip("-")
    return cleaned or "scene"


def inject_export_subtitles(html: str, scene: Scene) -> str:
    html = strip_existing_subtitles(html)
    subtitles = render_subtitles(scene)
    if not subtitles:
        return html
    subtitles = f"{subtitles}\n{export_subtitle_runtime()}"
    if "</main>" in html:
        return html.replace("</main>", f"{subtitles}\n</main>", 1)
    if "</body>" in html:
        return html.replace("</body>", f"{subtitles}\n</body>", 1)
    return f"{html}{subtitles}"


def inject_export_visual_timeline(html: str, scene: Scene) -> str:
    timeline = []
    if scene.background.html:
        raw = scene.background.html.design.get("visual_timeline")
        if isinstance(raw, list):
            timeline = raw
    if not timeline:
        return html
    script = export_visual_timeline_runtime(timeline)
    if "</body>" in html:
        return html.replace("</body>", f"{script}\n</body>", 1)
    return f"{html}{script}"


def export_visual_timeline_runtime(timeline: list) -> str:
    payload = json.dumps(timeline, ensure_ascii=False)
    return f"""<script>
(function(){{
  const visualTimeline = {payload};
  function applyVisualTimeline() {{
    const nodes = Array.from(document.querySelectorAll('.step-fragment,[data-step-start]'))
      .filter((node) => !node.matches('.mg-overlay,.subtitle-line'));
    nodes.forEach((node, index) => {{
      const item = visualTimeline[index];
      if (!item) return;
      const start = Number(item.start_seconds);
      if (Number.isFinite(start)) node.dataset.stepStart = String(Math.max(0, start));
      if (item.hold === false && item.end_seconds !== null && item.end_seconds !== undefined && item.end_seconds !== '') {{
        const end = Number(item.end_seconds);
        if (Number.isFinite(end)) node.dataset.stepEnd = String(Math.max(0, end));
      }} else {{
        delete node.dataset.stepEnd;
      }}
    }});
  }}
  window.addEventListener('message', applyVisualTimeline);
  applyVisualTimeline();
}})();
</script>"""


def strip_existing_subtitles(html: str) -> str:
    return re.sub(
        r'<div\b(?=[^>]*\bsubtitle-layer\b)[^>]*>.*?</div>',
        "",
        html,
        flags=re.I | re.S,
    )


def export_subtitle_runtime() -> str:
    return """<script>
(function(){
  function bounds(el) {
    const start = Number(el.dataset.start || 0);
    const rawEnd = el.dataset.end || '';
    const end = rawEnd === '' ? 99999 : Number(rawEnd);
    return { start, end };
  }
  function syncExportSubtitles(t) {
    document.querySelectorAll('.subtitle-line').forEach((el) => {
      const b = bounds(el);
      el.classList.toggle('is-active', t >= b.start && t <= b.end);
    });
  }
  window.addEventListener('message', (event) => {
    if (event.data && event.data.type === 'studio:set-time') syncExportSubtitles(Number(event.data.time || 0));
  });
  syncExportSubtitles(0);
})();
</script>"""
