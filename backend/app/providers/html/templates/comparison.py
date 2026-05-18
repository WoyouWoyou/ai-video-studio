from app.core.plan_schema import GlobalSettings, Scene
from app.providers.html.templates.common import esc, render_cards, render_document


def render(scene: Scene, settings: GlobalSettings, export_mode: bool = False) -> str:
    body = f"""
    <section class="content">
      <div>
        <div class="kicker">{esc(scene.scene_kicker or "COMPARISON")}</div>
        <h2>{esc(scene.scene_title)}</h2>
        <p class="summary">{esc(scene.scene_summary or "")}</p>
      </div>
      {render_cards(scene, 2)}
    </section>
    """
    return render_document(scene, settings, "comparison", body, export_mode)

