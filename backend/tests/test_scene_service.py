from app.core.plan_schema import MgOverlay
from app.services.scene_service import SceneService


def test_scene_service_add_duplicate_and_reorder(store):
    plan = store.create_project("Architecture")
    service = SceneService(store)

    added = service.add_scene(plan.global_settings.project_id)
    clone = service.duplicate_scene(plan.global_settings.project_id, added.scene_id)
    reordered = service.reorder_scenes(plan.global_settings.project_id, [clone.scene_id, added.scene_id])

    assert [scene.scene_id for scene in reordered.scenes] == [clone.scene_id, added.scene_id]
    assert clone.scene_title.endswith("副本")


def test_scene_service_overlay_mutations(store):
    plan = store.create_project("Architecture")
    service = SceneService(store)
    scene = plan.scenes[0]

    overlay = service.create_overlay(plan.global_settings.project_id, scene.scene_id, MgOverlay(overlay_id="", type="caption"))
    overlay.content.title = "Updated"
    service.update_overlay(plan.global_settings.project_id, scene.scene_id, overlay.overlay_id, overlay)
    service.delete_overlay(plan.global_settings.project_id, scene.scene_id, overlay.overlay_id)

    saved = store.load(plan.global_settings.project_id)
    assert all(item.overlay_id != overlay.overlay_id for item in saved.scenes[0].mg_overlays)
