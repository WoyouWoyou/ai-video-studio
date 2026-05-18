def test_create_load_project(store):
    plan = store.create_project("Demo", "horizontal")
    loaded = store.load(plan.global_settings.project_id)
    assert loaded.global_settings.project_name == "Demo"
    assert len(loaded.scenes) == 1

