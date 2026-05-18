from functools import lru_cache

from fastapi import Depends

from app.capabilities import CapabilityRegistry
from app.core.plan_store import PlanStore
from app.providers.html.registry import HtmlRegistry
from app.providers.html.ai_html import AiHtmlGenerator
from app.providers.image.bailian_wanx import BailianWanxProvider
from app.providers.image.gemini_banana import GeminiBananaProvider
from app.providers.image.registry import ImageRegistry
from app.providers.image.stable_diffusion import StableDiffusionProvider
from app.providers.tts.edge_tts import EdgeTtsProvider
from app.providers.tts.registry import TtsRegistry
from app.providers.script.ai_script import AiScriptSplitter
from app.services.media_service import MediaService
from app.services.scene_service import SceneService
from app.services.script_service import ScriptService
from app.settings import get_settings


@lru_cache
def get_plan_store() -> PlanStore:
    return PlanStore(get_settings().resolved_projects_dir)


@lru_cache
def get_tts_registry() -> TtsRegistry:
    return TtsRegistry(EdgeTtsProvider(get_settings().resolved_edge_tts_dir))


@lru_cache
def get_image_registry() -> ImageRegistry:
    settings = get_settings()
    return ImageRegistry(
        [
            GeminiBananaProvider(settings.gemini_api_key, settings.gemini_image_model),
            BailianWanxProvider(settings.dashscope_api_key, settings.bailian_image_model),
            StableDiffusionProvider(settings.sd_api_base, settings.sd_default_sampler, settings.sd_default_steps),
        ]
    )


@lru_cache
def get_html_registry() -> HtmlRegistry:
    return HtmlRegistry()


@lru_cache
def get_ai_html_generator() -> AiHtmlGenerator:
    settings = get_settings()
    return AiHtmlGenerator(settings.ai_html_api_key, settings.ai_html_api_base, settings.ai_html_model)


@lru_cache
def get_ai_script_splitter() -> AiScriptSplitter:
    settings = get_settings()
    return AiScriptSplitter(settings.ai_html_api_key, settings.ai_html_api_base, settings.ai_html_model)


def get_scene_service(store: PlanStore = Depends(get_plan_store)) -> SceneService:
    return SceneService(store)


def get_media_service(store: PlanStore = Depends(get_plan_store)) -> MediaService:
    return MediaService(store)


def get_script_service(ai_splitter=Depends(get_ai_script_splitter), store: PlanStore = Depends(get_plan_store)) -> ScriptService:
    return ScriptService(store, ai_splitter)


def get_capability_registry(
    tts=Depends(get_tts_registry),
    images=Depends(get_image_registry),
    html=Depends(get_html_registry),
    ai_html=Depends(get_ai_html_generator),
    ai_script=Depends(get_ai_script_splitter),
) -> CapabilityRegistry:
    return CapabilityRegistry(
        tts,
        images,
        html,
        ai_html,
        ai_script,
    )
