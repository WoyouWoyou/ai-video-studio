from app.exporter.v11_bridge import V11Bridge
from app.providers.html.registry import HtmlRegistry


def test_bridge_materializes_index(store, tmp_path):
    plan = store.create_project("Bridge", "horizontal")
    plan.scenes[0].audio.asset_path = "assets/audio/scene-01.mp3"
    bridge = V11Bridge(HtmlRegistry())
    out = bridge.materialize_export_project(plan, store.project_dir(plan.global_settings.project_id), tmp_path / "export")
    assert (out / "index.html").exists()
    assert (out / "scenes" / f"{plan.scenes[0].scene_id}.html").exists()
    index = (out / "index.html").read_text(encoding="utf-8")
    assert 'data-start="0"' in index
    assert 'window.__timelines' in index
    assert 'id="scene-frame-1-' in index
    assert 'class="clip scene-frame"' in index
    assert 'id="scene-audio-1-' in index


def test_bridge_rebuilds_export_subtitles_from_current_scene(store, tmp_path):
    plan = store.create_project("Bridge subtitles", "horizontal")
    scene = plan.scenes[0]
    scene.narration_text = "这是新的导出口播。"
    scene.narration_segments[0].voiceover_text = "这是新的导出口播。"
    scene.scene_duration_seconds = 4
    scene.background.html.rendered_html_path = "assets/html/stale.html"
    source_dir = store.project_dir(plan.global_settings.project_id)
    stale = source_dir / "assets/html/stale.html"
    stale.parent.mkdir(parents=True, exist_ok=True)
    stale.write_text(
        '<!doctype html><html><body><main class="scene"><div class="subtitle-layer bottom"><p class="subtitle-line">旧字幕</p></div></main></body></html>',
        encoding="utf-8",
    )

    out = V11Bridge(HtmlRegistry()).materialize_export_project(plan, source_dir, tmp_path / "export")
    html = (out / "scenes" / f"{scene.scene_id}.html").read_text(encoding="utf-8")

    assert "旧字幕" not in html
    assert "这是新的导出口播。" in html
    assert html.count("subtitle-layer") == 1
    assert "syncExportSubtitles" in html


def test_bridge_injects_visual_timeline_override(store, tmp_path):
    plan = store.create_project("Bridge visual timeline", "horizontal")
    scene = plan.scenes[0]
    scene.background.html.design["visual_timeline"] = [
        {"index": 0, "label": "A", "start_seconds": 1.5, "end_seconds": None, "hold": True}
    ]
    source_dir = store.project_dir(plan.global_settings.project_id)
    scene.background.html.rendered_html_path = "assets/html/timeline.html"
    rendered = source_dir / scene.background.html.rendered_html_path
    rendered.parent.mkdir(parents=True, exist_ok=True)
    rendered.write_text(
        '<!doctype html><html><body><main class="scene"><div class="step-fragment" data-step-start="0">A</div></main></body></html>',
        encoding="utf-8",
    )

    out = V11Bridge(HtmlRegistry()).materialize_export_project(plan, source_dir, tmp_path / "export")
    html = (out / "scenes" / f"{scene.scene_id}.html").read_text(encoding="utf-8")

    assert "visualTimeline" in html
    assert '"start_seconds": 1.5' in html
