from __future__ import annotations

import html

from app.core.plan_schema import GlobalSettings, MgOverlay, Scene
from app.providers.html.common_css import common_css


def esc(value: object) -> str:
    return html.escape(str(value or ""), quote=True)


def render_document(scene: Scene, settings: GlobalSettings, layout_class: str, body: str, export_mode: bool = False) -> str:
    duration = scene.scene_duration_seconds or 3
    common_href = "../assets/html/common.css" if export_mode else f"/static/projects/{settings.project_id}/assets/html/common.css"
    composition_attrs = (
        f'data-composition-id="{esc(scene.scene_id)}" data-width="{settings.resolution.width}" '
        f'data-height="{settings.resolution.height}" data-duration="{duration}"'
        if export_mode
        else ""
    )
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <link rel="stylesheet" href="{common_href}" />
  <style>{layout_css(settings)}</style>
</head>
<body>
  <main class="scene {layout_class}" {composition_attrs}>
    {body}
    {render_overlays(scene)}
    {render_subtitles(scene)}
  </main>
  <script>{timeline_script(scene)}</script>
</body>
</html>"""


def base_css(settings: GlobalSettings) -> str:
    return common_css(settings)


def layout_css(settings: GlobalSettings) -> str:
    return ""


def render_cards(scene: Scene, limit: int = 3) -> str:
    cards = []
    for overlay in scene.mg_overlays[:limit]:
        title = overlay.content.title or overlay.type
        body = overlay.content.body or scene.scene_summary or ""
        start = overlay.reveal_at_seconds or 0
        end = overlay.exit_at_seconds or ""
        cards.append(f'<article class="card step-fragment" data-step-start="{start}" data-step-end="{end}"><h3>{esc(title)}</h3><p>{esc(body)}</p></article>')
    if not cards:
        cards = [
            '<article class="card"><h3>背景</h3><p>生成图片或 HTML 视觉。</p></article>',
            '<article class="card"><h3>口播</h3><p>Edge TTS 与字幕时间轴。</p></article>',
            '<article class="card"><h3>MG</h3><p>半透明标题、小结、卡片。</p></article>',
        ]
    return '<section class="card-grid">' + "".join(cards) + "</section>"


def render_subtitles(scene: Scene) -> str:
    cfg = scene.subtitle_config
    if not cfg.enabled:
        return ""
    lines = []
    if cfg.mode == "word" and scene.audio.word_timestamps:
        words = scene.audio.word_timestamps
        for idx, word in enumerate(words):
            start = max(0, idx - 8)
            end = min(len(words), idx + 9)
            visible = []
            for visible_idx, item in enumerate(words[start:end], start=start):
                text = esc(item.text)
                visible.append(f'<span class="word-hot">{text}</span>' if visible_idx == idx else f"<span>{text}</span>")
            next_start = words[idx + 1].start if idx < len(words) - 1 else word.end
            lines.append(f'<p class="subtitle-line" data-start="{word.start:.3f}" data-end="{next_start:.3f}">{"".join(visible)}</p>')
    else:
        for idx, segment in enumerate(scene.narration_segments):
            start = segment.start_seconds or 0
            end = scene.scene_duration_seconds or start + 2
            if idx < len(scene.narration_segments) - 1:
                end = scene.narration_segments[idx + 1].start_seconds or end
            text = esc(segment.voiceover_text)
            lines.append(f'<p class="subtitle-line" data-start="{start:.3f}" data-end="{end:.3f}">{text}</p>')
    if not lines:
        return ""
    return f"""<div class="subtitle-layer {cfg.position}" style="--subtitle-offset:{cfg.bottom_offset_px}px;--subtitle-color:{cfg.color};--subtitle-bg:{cfg.background};--subtitle-size:{cfg.font_size_px}px;--highlight-color:{cfg.highlight_color};--highlight-bg:{cfg.highlight_bg};">{''.join(lines)}</div>"""


def render_overlays(scene: Scene) -> str:
    return "".join(render_overlay(item) for item in scene.mg_overlays if item.enabled)


def render_overlay(overlay: MgOverlay) -> str:
    pos = position_css(overlay)
    style = overlay.style
    chips = "".join(f'<span class="chip">{esc(chip)}</span>' for chip in overlay.content.chips)
    blur = " blur" if style.blur_backdrop else ""
    return f"""<aside class="mg-overlay{blur}" id="{esc(overlay.overlay_id)}" data-overlay-id="{esc(overlay.overlay_id)}" data-start="{overlay.reveal_at_seconds or 0}" data-end="{overlay.exit_at_seconds or ''}" data-enter="{overlay.motion.enter}" style="{pos};--bg:{style.background};--text:{style.text_color};--pad:{style.padding_px}px;--radius:{style.border_radius_px}px;--height:auto;--accent:{style.accent_color};">
  <h4>{esc(overlay.content.title)}</h4>
  <p>{esc(overlay.content.body)}</p>
  <div class="chips">{chips}</div>
</aside>"""


def position_css(overlay: MgOverlay) -> str:
    p = overlay.position
    width = p.width_px or 520
    base = f"--width:{width}px;"
    x = p.offset_x
    y = p.offset_y
    if p.preset == "top-left":
        return base + f"left:{64+x}px;top:{64+y}px;"
    if p.preset == "top-center":
        return base + f"left:50%;top:{64+y}px;transform:translateX(-50%);"
    if p.preset == "top-right":
        return base + f"right:{64-x}px;top:{64+y}px;"
    if p.preset == "center":
        return base + f"left:50%;top:50%;transform:translate(-50%,-50%) translate({x}px,{y}px);"
    if p.preset == "bottom-center":
        return base + f"left:50%;bottom:{76-y}px;transform:translateX(-50%);"
    if p.preset == "custom":
        return base + f"left:{x}px;top:{y}px;"
    return base + f"left:50%;bottom:{124-y}px;transform:translateX(-50%);"


def timeline_script(scene: Scene) -> str:
    duration = float(scene.scene_duration_seconds or 3)
    return """
(function(){{
  const sceneDuration = __SCENE_DURATION__;
  function bounds(el) {
    const start = Number(el.dataset.start || el.dataset.stepStart || 0);
    const rawEnd = el.dataset.end || el.dataset.stepEnd || '';
    const end = rawEnd === '' ? 99999 : Number(rawEnd);
    return { start, end };
  }
  function setSceneTime(t) {
    const complete = t >= sceneDuration - 0.05;
    document.querySelector('.scene')?.classList.toggle('is-complete', complete);
    const timed = Array.from(document.querySelectorAll('.mg-overlay,.step-fragment,[data-step-start],.subtitle-line'));
    timed.forEach((el) => {
      const b = bounds(el);
      const isSubtitle = el.matches('.subtitle-line');
      const isVisual = el.matches('.step-fragment,[data-step-start]') && !el.matches('.mg-overlay,.subtitle-line');
      if (isSubtitle) {
        el.classList.toggle('is-active', t >= b.start && t <= b.end);
        return;
      }
      el.classList.toggle('is-active', (complete && isVisual) || (t >= b.start && t <= b.end));
    });
  }
  window.__setStudioSceneTime = setSceneTime;
  window.addEventListener('message', (event) => {
    if (event.data && event.data.type === 'studio:set-time') setSceneTime(Number(event.data.time || 0));
  });
  setSceneTime(0);
}})();
""".replace("__SCENE_DURATION__", f"{duration:.3f}").replace("(function(){{", "(function(){").replace("}})();", "})();")
