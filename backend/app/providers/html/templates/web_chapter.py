from __future__ import annotations

from app.core.plan_schema import GlobalSettings, Scene
from app.providers.html.templates.common import esc, render_document


def render(scene: Scene, settings: GlobalSettings, export_mode: bool = False, fallback_reason: str = "") -> str:
    beats = scene_beats(scene)
    nodes = []
    cards = []
    for idx, beat in enumerate(beats, start=1):
        end = beat["end"] if beat["end"] is not None else ""
        nodes.append(
            f"""<div class="wv__node" data-step-start="{beat['start']:.3f}" data-step-end="{end}">
              <span>{idx:02d}</span>
              <b>{esc(beat['headline'])}</b>
            </div>"""
        )
        cards.append(
            f"""<article class="wv__beat step-fragment" data-step-start="{beat['start']:.3f}" data-step-end="{end}">
              <div class="wv__beat-index">STEP {idx:02d}</div>
              <h3>{esc(beat['headline'])}</h3>
              <p>{esc(beat['text'])}</p>
            </article>"""
        )
    visual_direction = ""
    if scene.background.html and scene.background.html.design:
        visual_direction = str(scene.background.html.design.get("ai_script_html_direction") or "")
    fallback = f'<div class="wv__fallback">fallback · {esc(fallback_reason)}</div>' if fallback_reason else ""
    body = f"""
    <section class="content wv">
      <div class="wv__hero step-fragment" data-step-start="0" data-step-end="">
        <div class="kicker">{esc(scene.scene_kicker or "WEB VIDEO CHAPTER")}</div>
        <h1>{esc(scene.scene_title)}</h1>
        <p class="summary">{esc(scene.scene_summary or scene.narration_text)}</p>
        {fallback}
      </div>
      <div class="wv__diagram" aria-hidden="true">
        <div class="wv__orbit wv__orbit--one"></div>
        <div class="wv__orbit wv__orbit--two"></div>
        <div class="wv__spine">{''.join(nodes)}</div>
      </div>
      <aside class="wv__side">
        <div class="wv__label">visual direction</div>
        <p>{esc(visual_direction or "按口播节拍逐步揭示：先给主观点，再点亮关系图，最后落到小结卡片。")}</p>
      </aside>
      <section class="wv__beats">{''.join(cards)}</section>
    </section>
    """
    return render_document(scene, settings, "web-chapter", body, export_mode)


def scene_beats(scene: Scene) -> list[dict]:
    duration = float(scene.scene_duration_seconds or 7)
    segments = scene.narration_segments or []
    if not segments:
        return [{"headline": "核心观点", "text": scene.narration_text, "start": 0.4, "end": duration}]
    beats = []
    for idx, segment in enumerate(segments[:4]):
        start = float(segment.start_seconds or (0.6 + idx * max(1.0, duration / max(len(segments), 1))))
        end = float(segments[idx + 1].start_seconds or duration) if idx < len(segments) - 1 else duration
        beats.append(
            {
                "headline": segment.headline or f"节拍 {idx + 1}",
                "text": segment.voiceover_text,
                "start": max(0, start),
                "end": max(start + 0.6, end),
            }
        )
    return beats
