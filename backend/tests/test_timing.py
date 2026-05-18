from app.core.timing import resolve_timeline


def test_resolve_timeline_sets_scene_duration(store):
    plan = store.create_project("Timing", "horizontal")
    plan.scenes[0].audio.duration_seconds = 4.2
    resolved = resolve_timeline(plan)
    assert resolved.scenes[0].scene_start_seconds == 0
    assert resolved.scenes[0].scene_duration_seconds == 4.2
    assert resolved.global_settings.total_duration_seconds == 4.2

