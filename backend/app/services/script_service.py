from __future__ import annotations

from app.core.errors import NotFoundError, ProviderUnavailableError, StudioError
from app.core.plan_schema import Plan
from app.core.plan_store import PlanStore
from app.core.script_splitter import ai_specs_into_plan, draft_into_plan, make_script_review_draft, split_script, split_script_into_plan
from app.models.api_dto import SceneAiDraftRequest, ScriptImportRequest, ScriptReviewApproveRequest


class ScriptService:
    def __init__(self, store: PlanStore, ai_splitter) -> None:
        self.store = store
        self.ai_splitter = ai_splitter

    async def import_script(self, pid: str, payload: ScriptImportRequest) -> Plan:
        plan = self.store.load(pid)
        effective_model = self.resolve_ai_model(
            payload.model,
            plan.global_settings.ai_models.script_split_model,
            plan.global_settings.ai_models.llm_model,
        )
        if payload.review_first:
            specs = await self.build_specs(payload, effective_model)
            plan.script_review_draft = make_script_review_draft(
                payload.script,
                specs,
                payload.replace,
                "ai" if payload.use_ai else "local",
                payload.direction,
                effective_model,
                payload.theme,
            )
            return self.store.save(pid, plan)
        if payload.use_ai:
            specs = await self.build_specs(payload, effective_model)
            updated = ai_specs_into_plan(plan, specs, payload.replace)
        else:
            updated = split_script_into_plan(plan, payload.script, payload.replace)
        return self.store.save(pid, updated)

    def approve_review(self, pid: str, payload: ScriptReviewApproveRequest) -> Plan:
        plan = self.store.load(pid)
        draft = plan.script_review_draft
        if draft is None or draft.status != "pending":
            raise NotFoundError("No pending script review draft")
        if payload.draft_id and payload.draft_id != draft.draft_id:
            raise NotFoundError("Script review draft id does not match")
        return self.store.save(pid, draft_into_plan(plan, draft))

    def discard_review(self, pid: str) -> Plan:
        plan = self.store.load(pid)
        plan.script_review_draft = None
        return self.store.save(pid, plan)

    async def build_specs(self, payload: ScriptImportRequest, model: str | None = None) -> list[dict]:
        if payload.use_ai:
            if not self.ai_splitter.is_available():
                raise ProviderUnavailableError("AI script splitter is not configured. Set AI_HTML_API_KEY first.")
            return await self.ai_splitter.split(payload.script, payload.direction, model)
        return [{"narration_text": chunk, "summary": chunk[:72], "title": f"分镜 {index:02d}"} for index, chunk in enumerate(split_script(payload.script), start=1)]

    async def draft_scene(self, pid: str, sid: str, payload: SceneAiDraftRequest) -> dict:
        if not payload.scene_content.strip():
            raise StudioError("分镜内容不能为空")
        plan = self.store.load(pid)
        scene = next((item for item in plan.scenes if item.scene_id == sid), None)
        if scene is None:
            raise NotFoundError(f"Scene {sid} not found")
        if not self.ai_splitter.is_available():
            raise ProviderUnavailableError("AI script splitter is not configured. Set AI_HTML_API_KEY first.")
        effective_model = self.resolve_ai_model(
            payload.model,
            plan.global_settings.ai_models.script_split_model,
            plan.global_settings.ai_models.llm_model,
        )
        direction = payload.direction or (
            "单个分镜整理：如果用户给出口播，严格保留口播；根据分镜内容补齐信息池、开发计划、视觉元素、"
            "推荐 HTML 布局、MG 标题卡和最后定格画面。"
        )
        draft = await self.ai_splitter.draft_scene(
            payload.scene_content,
            payload.narration_text,
            direction,
            effective_model,
        )
        draft["model"] = effective_model
        return draft

    def resolve_ai_model(self, *candidates: str | None) -> str | None:
        models = [str(item).strip() for item in [*candidates, getattr(self.ai_splitter, "default_model", "")] if str(item or "").strip()]
        api_base = str(getattr(self.ai_splitter, "api_base", ""))
        if "deepseek" in api_base:
            valid = {"deepseek-v4-pro", "deepseek-v4-flash"}
            return next((model for model in models if model in valid), "deepseek-v4-pro")
        return models[0] if models else None
