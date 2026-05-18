from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel

from app.core.plan_schema import MgOverlay, Scene


class CreateProjectRequest(BaseModel):
    project_name: str = "Untitled video"
    video_format: Literal["horizontal", "vertical"] = "horizontal"


class AddSceneRequest(BaseModel):
    after_scene_id: str | None = None
    template: str | None = None


class ReorderScenesRequest(BaseModel):
    order: list[str]


class SceneAiDraftRequest(BaseModel):
    scene_content: str
    narration_text: str = ""
    model: str | None = None
    direction: str = ""


class TtsRequest(BaseModel):
    force: bool = False


class ImageRequest(BaseModel):
    provider: str | None = None
    prompt: str | None = None
    reference_images: list[str] = []
    seed: int | None = None
    model: str | None = None


class HtmlRequest(BaseModel):
    layout: str | None = None
    design: dict[str, Any] | None = None


class AiHtmlRequest(BaseModel):
    theme: str = "xiaohongshu-white"
    layout: str = "cover"
    animation: str = "fade-up"
    extra_prompt: str = ""
    model: str | None = None


class ExportRequest(BaseModel):
    quality: Literal["draft", "standard", "high"] = "standard"
    scene_ids: list[str] | None = None


class CreateOverlayRequest(BaseModel):
    overlay: MgOverlay


class ScriptImportRequest(BaseModel):
    script: str
    replace: bool = True
    use_ai: bool = False
    model: str | None = None
    direction: str = ""
    review_first: bool = False
    theme: str = "newsroom"


class ScriptReviewApproveRequest(BaseModel):
    draft_id: str | None = None
