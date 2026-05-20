import pytest

from app.models.api_dto import AiHtmlRequest
from app.services.media_service import MediaService


class FakeAiHtmlGenerator:
    api_base = "https://api.example.test/v1"
    default_model = "model-default"

    def is_available(self):
        return True

    async def generate(self, scene, settings, theme, layout, animation, extra_prompt="", model=None):
        body = " ".join(["content"] * 360)
        return f"""<!doctype html><html><body>
        <main class="scene">
          <section class="grid card" data-step-start="0"><svg></svg>{body}</section>
          <section class="card chart" data-step-start="1">{body}</section>
        </main>
        </body></html>"""


@pytest.mark.asyncio
async def test_generate_ai_html_records_prompt_log(store):
    plan = store.create_project("Prompt log")
    scene = plan.scenes[0]
    service = MediaService(store)

    await service.generate_ai_html(
        plan.global_settings.project_id,
        scene.scene_id,
        AiHtmlRequest(
            theme="xiaohongshu-white",
            layout="web-chapter",
            animation="fade-up",
            extra_prompt="需要柱状图和政策卡片",
            model="model-scene",
        ),
        FakeAiHtmlGenerator(),
    )

    saved = store.load(plan.global_settings.project_id)
    logs = saved.scenes[0].background.html.design["ai_prompt_logs"]

    assert len(logs) == 1
    assert logs[0]["status"] == "success"
    assert logs[0]["model"] == "model-scene"
    assert "需要柱状图和政策卡片" in logs[0]["user_prompt"]
    assert logs[0]["messages"][0]["role"] == "system"
