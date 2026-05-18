from app.core.plan_schema import GlobalSettings, Scene
from app.providers.html.templates.common import esc, render_document


def render(scene: Scene, settings: GlobalSettings, export_mode: bool = False) -> str:
    items = "".join(
        f'<article class="card"><h3>{esc(seg.headline or seg.segment_id)}</h3><p>{esc(seg.voiceover_text)}</p></article>'
        for seg in scene.narration_segments
    )
    body = f"""
    <section class="content">
      <div>
        <div class="kicker">{esc(scene.scene_kicker or "TIMELINE")}</div>
        <h2>{esc(scene.scene_title)}</h2>
        <p class="summary">{esc(scene.scene_summary or "")}</p>
      </div>
      <section class="card-grid">{items}</section>
    </section>
    """
    return render_document(scene, settings, "timeline", body, export_mode)

