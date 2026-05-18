from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal

from pydantic import BaseModel, Field


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Resolution(BaseModel):
    width: int = 1920
    height: int = 1080


class AiModelSettings(BaseModel):
    llm_model: str = "gpt-4.1"
    script_split_model: str = ""
    html_model: str = ""
    image_provider: Literal["gemini-banana", "bailian-wanx", "stable-diffusion"] = "gemini-banana"
    image_model: str = ""
    video_provider: str = ""
    video_model: str = ""
    notes: str = ""


class GlobalSettings(BaseModel):
    project_name: str
    project_id: str
    composition_id: str
    video_format: Literal["horizontal", "vertical"] = "horizontal"
    aspect_ratio: Literal["16:9", "9:16"] = "16:9"
    resolution: Resolution = Field(default_factory=Resolution)
    fps: int = 30
    voice: str = "zh-CN-XiaoxiaoNeural"
    theme: str = "xiaohongshu-white"
    reveal_lead_seconds: float = 1.0
    segment_intro_seconds: float = 0.5
    segment_outro_seconds: float = 0.55
    image_provider_default: Literal["gemini-banana", "bailian-wanx", "stable-diffusion"] = "gemini-banana"
    tts_provider_default: Literal["edge-tts"] = "edge-tts"
    ai_models: AiModelSettings = Field(default_factory=AiModelSettings)
    total_duration_seconds: float | None = None
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class WordTimestamp(BaseModel):
    text: str
    start: float
    end: float


class NarrationSegment(BaseModel):
    segment_id: str
    headline: str | None = None
    voiceover_text: str
    start_seconds: float | None = None


class TtsConfig(BaseModel):
    provider: Literal["edge-tts"] = "edge-tts"
    voice: str = "zh-CN-XiaoxiaoNeural"
    rate: str = "+0%"
    pitch: str = "default"
    volume: str = "+0%"


class AudioMeta(BaseModel):
    asset_path: str | None = None
    duration_seconds: float | None = None
    word_timestamps: list[WordTimestamp] = Field(default_factory=list)
    generated_at: datetime | None = None
    tts_signature: str | None = None


class GenerationMeta(BaseModel):
    model: str | None = None
    aspect_ratio: str | None = None
    seed: int | None = None
    generated_at: datetime | None = None


class ImageBackground(BaseModel):
    source: Literal["generated", "upload"] = "generated"
    provider: Literal["gemini-banana", "bailian-wanx", "stable-diffusion"] = "gemini-banana"
    asset_path: str | None = None
    prompt: str | None = None
    reference_images: list[str] = Field(default_factory=list)
    generation_meta: GenerationMeta | None = None


class HtmlBackground(BaseModel):
    layout: Literal["cover", "bullets", "timeline", "comparison", "three-column", "cta", "web-chapter"] = "cover"
    design: dict[str, Any] = Field(default_factory=dict)
    rendered_html_path: str | None = None


class Background(BaseModel):
    type: Literal["image", "html"] = "html"
    image: ImageBackground | None = Field(default_factory=ImageBackground)
    html: HtmlBackground | None = Field(default_factory=HtmlBackground)


class SubtitleConfig(BaseModel):
    enabled: bool = True
    mode: Literal["segment", "word"] = "word"
    font_family: str = "Noto Sans SC, sans-serif"
    font_size_px: int = 32
    color: str = "#ffffff"
    background: str = "rgba(0,0,0,0.54)"
    position: Literal["bottom", "center", "top"] = "bottom"
    bottom_offset_px: int = 108
    enter_animation: Literal["fade-blur", "rise", "none"] = "fade-blur"
    highlight_color: str = "#111111"
    highlight_bg: str = "#f8d766"


class MgOverlayContent(BaseModel):
    title: str | None = None
    body: str | None = None
    icon: str | None = None
    chips: list[str] = Field(default_factory=list)


class MgOverlayStyle(BaseModel):
    opacity: float = 0.85
    background: str = "rgba(18,18,18,0.56)"
    text_color: str = "#ffffff"
    border_radius_px: int = 22
    padding_px: int = 20
    blur_backdrop: bool = True
    accent_color: str = "#f8d766"


class MgOverlayMotion(BaseModel):
    enter: Literal["fade-blur", "rise-in", "fade-left", "fade-right", "zoom-pop"] = "rise-in"
    exit: Literal["fade-out", "fade-down", "shrink"] = "fade-out"
    enter_duration: float = 0.6
    exit_duration: float = 0.3


class MgOverlayPosition(BaseModel):
    preset: Literal["top-left", "top-center", "top-right", "center", "lower-third", "bottom-center", "custom"] = "lower-third"
    offset_x: int = 0
    offset_y: int = 0
    width_px: int | None = 520
    height_px: int | None = None


class MgOverlay(BaseModel):
    overlay_id: str
    type: Literal["title", "summary", "caption", "lower-third", "sticker", "mg-card", "progress-bar"] = "mg-card"
    enabled: bool = True
    segment_id: str | None = None
    reveal_at_seconds: float | None = 0
    duration_seconds: float | None = None
    exit_at_seconds: float | None = None
    position: MgOverlayPosition = Field(default_factory=MgOverlayPosition)
    content: MgOverlayContent = Field(default_factory=MgOverlayContent)
    style: MgOverlayStyle = Field(default_factory=MgOverlayStyle)
    motion: MgOverlayMotion = Field(default_factory=MgOverlayMotion)


class Scene(BaseModel):
    scene_id: str
    scene_title: str
    scene_kicker: str | None = None
    scene_summary: str | None = None
    page_label: str | None = None
    background: Background = Field(default_factory=Background)
    narration_text: str
    narration_segments: list[NarrationSegment] = Field(default_factory=list)
    tts_config: TtsConfig = Field(default_factory=TtsConfig)
    audio: AudioMeta = Field(default_factory=AudioMeta)
    subtitle_config: SubtitleConfig = Field(default_factory=SubtitleConfig)
    mg_overlays: list[MgOverlay] = Field(default_factory=list)
    scene_start_seconds: float | None = None
    scene_duration_seconds: float | None = None


class ScriptReviewScene(BaseModel):
    index: int
    title: str
    kicker: str | None = None
    summary: str
    source_material: str = ""
    narration_text: str
    target_duration_seconds: float = 7
    segments: list[dict[str, str]] = Field(default_factory=list)
    information_pool: list[str] = Field(default_factory=list)
    presentation_plan: list[str] = Field(default_factory=list)
    html_layout: str = "cover"
    html_direction: str = ""
    mg_title: str = ""
    mg_body: str = ""


class ScriptReviewDraft(BaseModel):
    draft_id: str
    status: Literal["pending", "approved", "discarded"] = "pending"
    source: Literal["ai", "local"] = "ai"
    replace: bool = True
    script: str
    direction: str = ""
    model: str | None = None
    theme: str = "newsroom"
    outline_markdown: str = ""
    review_notes: list[str] = Field(default_factory=list)
    scenes: list[ScriptReviewScene] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=utc_now)


class Plan(BaseModel):
    schema_version: Literal[2] = 2
    global_settings: GlobalSettings
    scenes: list[Scene] = Field(default_factory=list)
    script_review_draft: ScriptReviewDraft | None = None


class ProjectSummary(BaseModel):
    project_id: str
    project_name: str
    updated_at: datetime
    scene_count: int
    total_duration_seconds: float | None = None
