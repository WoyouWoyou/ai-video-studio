from __future__ import annotations

import hashlib
from typing import Any

import httpx

from app.core.errors import NotFoundError, ProviderUnavailableError
from app.core.plan_access import require_scene
from app.core.plan_schema import GenerationMeta, Scene, utc_now
from app.core.plan_store import PlanStore
from app.core.subtitle_segments import build_narration_segments
from app.core.timing import resolve_timeline
from app.models.api_dto import AiHtmlRequest, HtmlRequest, ImageRequest, TtsRequest
from app.providers.html.common_css import common_css, inject_common_assets
from app.providers.html.ai_html import SYSTEM_PROMPT, build_prompt
from app.providers.html.templates import web_chapter


class MediaService:
    def __init__(self, store: PlanStore) -> None:
        self.store = store

    def render_html(self, pid: str, sid: str, payload: HtmlRequest, registry) -> dict:
        plan = self.store.load(pid)
        scene = require_scene(plan, sid)
        if payload.layout and scene.background.html:
            scene.background.html.layout = payload.layout  # type: ignore[assignment]
        if payload.design and scene.background.html:
            scene.background.html.design = payload.design
        layout = scene.background.html.layout if scene.background.html else "cover"
        template = registry.get(layout)
        html = template.render(scene, plan.global_settings)
        self.write_common_css(pid, plan)
        rel_path = f"assets/html/{sid}.html"
        out = self.store.project_dir(pid) / rel_path
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html, encoding="utf-8")
        if scene.background.html:
            scene.background.html.rendered_html_path = rel_path
            scene.background.html.design["rendered_at"] = utc_now().isoformat()
        self.store.save(pid, plan)
        return {"rendered_html_path": rel_path, "html_url": self.store.asset_url(pid, rel_path), "html": html}

    def get_html(self, pid: str, sid: str) -> dict:
        plan = self.store.load(pid)
        self.write_common_css(pid, plan)
        rel_path = f"assets/html/{sid}.html"
        path = self.store.project_dir(pid) / rel_path
        if not path.exists():
            return {"rendered_html_path": None, "html_url": None, "html": ""}
        return {"rendered_html_path": rel_path, "html_url": self.store.asset_url(pid, rel_path), "html": path.read_text(encoding="utf-8")}

    async def generate_ai_html(self, pid: str, sid: str, payload: AiHtmlRequest, generator) -> dict:
        plan = self.store.load(pid)
        scene = require_scene(plan, sid)
        if not generator.is_available():
            raise ProviderUnavailableError("AI HTML provider is not configured. Set AI_HTML_API_KEY first.")
        design_prompt = ""
        if scene.background.html:
            design_prompt = str(scene.background.html.design.get("ai_extra_prompt") or "")
        extra_prompt = payload.extra_prompt or design_prompt
        fallback_reason = ""
        resolved_model = self.resolve_ai_model(
            generator,
            payload.model,
            plan.global_settings.ai_models.html_model,
            plan.global_settings.ai_models.llm_model,
        )
        prompt_log = self.build_ai_html_prompt_log(
            scene,
            plan.global_settings,
            payload,
            extra_prompt,
            resolved_model or getattr(generator, "default_model", None),
            getattr(generator, "api_base", ""),
        )
        try:
            html = await generator.generate(
                scene,
                plan.global_settings,
                payload.theme,
                payload.layout,
                payload.animation,
                extra_prompt,
                resolved_model,
            )
            html = inject_common_assets(html, plan.global_settings, duration_seconds=scene.scene_duration_seconds)
            if self.is_sparse_html(html):
                fallback_reason = "AI returned sparse chapter"
                html = web_chapter.render(scene, plan.global_settings, fallback_reason=fallback_reason)
        except Exception as exc:
            fallback_reason = self.describe_ai_error(exc)
            html = web_chapter.render(scene, plan.global_settings, fallback_reason=fallback_reason)
        self.write_common_css(pid, plan)
        rel_path = f"assets/html/{sid}.html"
        out = self.store.project_dir(pid) / rel_path
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html, encoding="utf-8")
        scene.background.type = "html"
        if scene.background.html:
            scene.background.html.rendered_html_path = rel_path
            if payload.layout in {"cover", "bullets", "timeline", "comparison", "three-column", "cta", "web-chapter"}:
                scene.background.html.layout = payload.layout  # type: ignore[assignment]
            scene.background.html.design.update(
                {
                    "ai_generated": True,
                    "html_ppt_theme": payload.theme,
                    "html_ppt_layout": payload.layout,
                    "html_ppt_animation": payload.animation,
                    "ai_extra_prompt": extra_prompt,
                    "ai_model": resolved_model,
                    "ai_fallback_reason": fallback_reason,
                    "ai_generated_at": utc_now().isoformat(),
                    "ai_prompt_logs": self.append_prompt_log(
                        scene.background.html.design.get("ai_prompt_logs"),
                        {
                            **prompt_log,
                            "status": "fallback" if fallback_reason else "success",
                            "fallback_reason": fallback_reason,
                            "rendered_html_path": rel_path,
                            "generated_at": utc_now().isoformat(),
                        },
                    ),
                }
            )
        self.store.save(pid, plan)
        return {
            "rendered_html_path": rel_path,
            "html_url": self.store.asset_url(pid, rel_path),
            "html": html,
            "fallback": bool(fallback_reason),
            "message": fallback_reason,
        }

    async def generate_image(self, pid: str, sid: str, payload: ImageRequest, registry) -> dict:
        plan = self.store.load(pid)
        scene = require_scene(plan, sid)
        image = scene.background.image
        if image is None:
            raise NotFoundError("Scene image background is missing")
        provider_name = payload.provider or image.provider or plan.global_settings.ai_models.image_provider
        provider = registry.get(provider_name)
        if not provider.is_available():
            raise ProviderUnavailableError(f"{provider_name} is not available", provider.requires_env)
        prompt = payload.prompt or image.prompt or scene.scene_summary or scene.narration_text
        rel_path = f"assets/images/{sid}.png"
        result = await provider.generate(
            prompt,
            self.store.project_dir(pid) / rel_path,
            plan.global_settings.aspect_ratio,
            f"{plan.global_settings.resolution.width}x{plan.global_settings.resolution.height}",
            [self.store.project_dir(pid) / ref for ref in payload.reference_images],
            payload.seed,
            payload.model or plan.global_settings.ai_models.image_model or None,
        )
        scene.background.type = "image"
        image.provider = provider_name  # type: ignore[assignment]
        image.prompt = prompt
        image.asset_path = rel_path
        image.generation_meta = GenerationMeta(model=result.model, seed=result.seed, aspect_ratio=plan.global_settings.aspect_ratio, generated_at=utc_now())
        self.store.save(pid, plan)
        return {"asset_path": rel_path, "image_url": self.store.asset_url(pid, rel_path), "generation_meta": image.generation_meta}

    def synthesize_tts(self, pid: str, sid: str, payload: TtsRequest, registry):
        plan = self.store.load(pid)
        scene = require_scene(plan, sid)
        text = scene.narration_text.strip()
        cfg = scene.tts_config
        signature = hashlib.sha256(f"{text}|{cfg.voice}|{cfg.rate}|{cfg.pitch}|{cfg.volume}".encode("utf-8")).hexdigest()
        if not payload.force and scene.audio.asset_path and scene.audio.tts_signature == signature:
            return scene.audio
        provider = registry.get(cfg.provider)
        if not provider.is_available():
            raise ProviderUnavailableError("edge-tts is not available")
        signature_short = signature[:16]
        audio_rel = f"assets/audio/{sid}-{signature_short}.mp3"
        subs_rel = f"assets/audio/{sid}-{signature_short}.subtitles.json"
        result = provider.synthesize(
            text,
            self.store.project_dir(pid) / audio_rel,
            cfg.voice,
            cfg.rate,
            cfg.pitch,
            cfg.volume,
            self.store.project_dir(pid) / subs_rel,
        )
        scene.audio.asset_path = audio_rel
        scene.audio.duration_seconds = result.duration_seconds
        scene.audio.word_timestamps = result.word_timestamps
        scene.audio.generated_at = utc_now()
        scene.audio.tts_signature = signature
        scene.narration_segments = build_narration_segments(text, result.duration_seconds)
        self.store.save(pid, resolve_timeline(plan))
        return scene.audio

    def write_common_css(self, pid: str, plan) -> None:
        rel_path = "assets/html/common.css"
        out = self.store.project_dir(pid) / rel_path
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(common_css(plan.global_settings), encoding="utf-8")

    def is_sparse_html(self, html: str) -> bool:
        textish = html.replace("<", " <")
        has_timing = "data-step-start" in html or "data-start" in html
        visual_markers = sum(marker in html for marker in ["<svg", "card", "grid", "diagram", "timeline", "pipeline", "node", "chart"])
        return len(textish) < 1800 or not has_timing or visual_markers < 2

    def describe_ai_error(self, exc: Exception) -> str:
        if isinstance(exc, httpx.HTTPStatusError):
            response_text = " ".join(exc.response.text.split())
            if len(response_text) > 260:
                response_text = f"{response_text[:260]}..."
            return f"AI HTTP {exc.response.status_code}: {response_text or exc.response.reason_phrase}"
        if isinstance(exc, httpx.RequestError):
            return f"AI request error: {type(exc).__name__}"
        return f"AI failed: {type(exc).__name__}"

    def resolve_ai_model(self, generator, *candidates: str | None) -> str | None:
        models = [str(item).strip() for item in [*candidates, getattr(generator, "default_model", "")] if str(item or "").strip()]
        api_base = str(getattr(generator, "api_base", ""))
        if "deepseek" in api_base:
            valid = {"deepseek-v4-pro", "deepseek-v4-flash"}
            return next((model for model in models if model in valid), "deepseek-v4-pro")
        return models[0] if models else None

    def build_ai_html_prompt_log(
        self,
        scene: Scene,
        settings,
        payload: AiHtmlRequest,
        extra_prompt: str,
        model: str | None,
        api_base: str,
    ) -> dict[str, Any]:
        user_prompt = build_prompt(scene, settings, payload.theme, payload.layout, payload.animation, extra_prompt)
        return {
            "kind": "ai-html",
            "scene_id": scene.scene_id,
            "scene_title": scene.scene_title,
            "model": model,
            "api_base": api_base,
            "theme": payload.theme,
            "layout": payload.layout,
            "animation": payload.animation,
            "extra_prompt": extra_prompt,
            "system_prompt": SYSTEM_PROMPT,
            "user_prompt": user_prompt,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
        }

    def append_prompt_log(self, value: Any, entry: dict[str, Any]) -> list[dict[str, Any]]:
        logs = value if isinstance(value, list) else []
        normalized = [item for item in logs if isinstance(item, dict)]
        return [entry, *normalized][:30]
