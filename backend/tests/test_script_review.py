from app.core.script_splitter import draft_into_plan, make_script_review_draft


def test_script_review_draft_blocks_until_approved(store):
    plan = store.create_project("Review", "horizontal")
    draft = make_script_review_draft(
        "这是一段测试口播。",
        [
            {
                "title": "审核分镜",
                "summary": "先审核，再生成。",
                "narration_text": "这是一段测试口播。",
                "html_direction": "使用公共 CSS token，按口播时间揭示内容。",
                "mg_title": "审核节点",
                "mg_body": "确认后进入制作。",
            }
        ],
    )
    plan.script_review_draft = draft
    saved = store.save(plan.global_settings.project_id, plan)

    assert saved.script_review_draft is not None
    assert saved.scenes[0].scene_title == "分镜 01"

    approved = draft_into_plan(saved, saved.script_review_draft)

    assert approved.script_review_draft is None
    assert approved.scenes[0].scene_title == "审核分镜"
    assert approved.scenes[0].background.html.design["ai_script_html_direction"]
