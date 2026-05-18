from app.core.plan_schema import GlobalSettings, Scene
from app.providers.html.templates.common import esc, render_cards, render_document


def render(scene: Scene, settings: GlobalSettings, export_mode: bool = False) -> str:
    body = f"""
    <section class="content">
      <div>
        <div class="kicker">{esc(scene.scene_kicker or "AI VIDEO STUDIO")}</div>
        <h1>{esc(scene.scene_title)}</h1>
        <p class="summary">{esc(scene.scene_summary or scene.narration_text)}</p>
      </div>
      {render_cards(scene)}
    </section>
    """
    return render_document(scene, settings, "cover", body, export_mode)

