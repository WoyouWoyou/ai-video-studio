from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter
from pydantic import BaseModel

from app.settings import get_settings, settings_env_file

router = APIRouter(prefix="/api/settings", tags=["settings"])


class AiRuntimeSettingsRequest(BaseModel):
    ai_html_api_key: str | None = None
    ai_html_api_base: str | None = None
    ai_html_model: str | None = None
    gemini_api_key: str | None = None
    gemini_image_model: str | None = None
    dashscope_api_key: str | None = None
    bailian_image_model: str | None = None
    sd_api_base: str | None = None
    sd_default_sampler: str | None = None
    sd_default_steps: int | None = None
    video_api_key: str | None = None
    video_api_base: str | None = None
    video_provider: str | None = None
    video_model: str | None = None


KEY_FIELDS = {"ai_html_api_key", "gemini_api_key", "dashscope_api_key", "video_api_key"}


@router.get("/ai")
def get_ai_settings():
    settings = get_settings()
    return {
        "env_path": str(env_path(settings.app_root)),
        "llm": {
            "api_base": settings.ai_html_api_base,
            "api_key_configured": bool(settings.ai_html_api_key),
            "api_key_masked": mask_secret(settings.ai_html_api_key),
            "model": settings.ai_html_model,
        },
        "image": {
            "gemini_api_key_configured": bool(settings.gemini_api_key),
            "gemini_api_key_masked": mask_secret(settings.gemini_api_key),
            "gemini_image_model": settings.gemini_image_model,
            "dashscope_api_key_configured": bool(settings.dashscope_api_key),
            "dashscope_api_key_masked": mask_secret(settings.dashscope_api_key),
            "bailian_image_model": settings.bailian_image_model,
            "sd_api_base": settings.sd_api_base,
            "sd_default_sampler": settings.sd_default_sampler,
            "sd_default_steps": settings.sd_default_steps,
        },
        "video": {
            "api_key_configured": bool(settings.video_api_key),
            "api_key_masked": mask_secret(settings.video_api_key),
            "api_base": settings.video_api_base,
            "provider": settings.video_provider,
            "model": settings.video_model,
        },
    }


@router.post("/ai")
def save_ai_settings(payload: AiRuntimeSettingsRequest):
    settings = get_settings()
    path = env_path(settings.app_root)
    current = read_env(path)
    updates = {}
    for field, value in payload.model_dump().items():
        if value is None:
            continue
        env_key = field.upper()
        if field in KEY_FIELDS and value == "":
            continue
        if field == "ai_html_api_base":
            value = normalize_chat_base(str(value))
        updates[env_key] = str(value)
    write_env(path, {**current, **updates})
    clear_runtime_caches()
    return get_ai_settings()


def env_path(app_root: Path) -> Path:
    return settings_env_file()


def clear_runtime_caches() -> None:
    get_settings.cache_clear()
    from app import deps

    deps.get_ai_html_generator.cache_clear()
    deps.get_ai_script_splitter.cache_clear()
    deps.get_image_registry.cache_clear()


def mask_secret(value: str) -> str:
    if not value:
        return ""
    if len(value) <= 8:
        return "****"
    return f"{value[:4]}****{value[-4:]}"


def normalize_chat_base(api_base: str) -> str:
    base = api_base.rstrip("/")
    suffix = "/chat/completions"
    if base.endswith(suffix):
        base = base[: -len(suffix)]
    return base.rstrip("/")


def read_env(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}
    result: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        result[key.strip()] = value.strip()
    return result


def write_env(path: Path, values: dict[str, str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    existing = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    seen: set[str] = set()
    lines: list[str] = []
    for line in existing:
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            lines.append(line)
            continue
        key = stripped.split("=", 1)[0].strip()
        if key in values:
            lines.append(f"{key}={values[key]}")
            seen.add(key)
        else:
            lines.append(line)
    missing = [(key, value) for key, value in values.items() if key not in seen]
    if missing and lines and lines[-1].strip():
        lines.append("")
    for key, value in missing:
        lines.append(f"{key}={value}")
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
