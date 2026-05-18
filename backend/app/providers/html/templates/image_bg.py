from app.core.plan_schema import GlobalSettings, Scene
from app.providers.html.templates.common import esc, render_document


def render(scene: Scene, settings: GlobalSettings, export_mode: bool = False) -> str:
    image = scene.background.image.asset_path if scene.background.image else None
    src = f"../{image}" if export_mode and image else f"/static/projects/{settings.project_id}/{image}" if image else ""
    bg = f'<img class="bg-image" src="{esc(src)}" alt="" /><div class="image-scrim"></div>' if src else ""
    body = f"""
    {bg}
    <section class="content">
      <div>
        <div class="kicker">{esc(scene.scene_kicker or "IMAGE BACKGROUND")}</div>
        <h1>{esc(scene.scene_title)}</h1>
        <p class="summary">{esc(scene.scene_summary or scene.narration_text)}</p>
      </div>
    </section>
    """
    return render_document(scene, settings, "image-bg", body, export_mode)

