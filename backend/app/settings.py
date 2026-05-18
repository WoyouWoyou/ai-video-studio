from functools import lru_cache
import os
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


def app_root() -> Path:
    return Path(__file__).resolve().parents[2]


def settings_env_file() -> Path:
    desktop_env_file = os.getenv("AI_VIDEO_STUDIO_ENV_FILE", "").strip()
    if desktop_env_file:
        return Path(desktop_env_file).expanduser().resolve()
    return app_root() / ".env"


class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_root: Path = Field(default_factory=app_root)
    studio_projects_dir: Path = Path("./studio-projects")
    edge_tts_scripts_dir: Path = Path("../skills/edge-tts/scripts")
    hyperframes_repo_dir: Path = Path("../hyperframes_case/hyperframes")
    hyperframes_bin: str = ""
    frontend_dist_dir: Path = Path("./frontend/dist")
    hyperframes_default_quality: Literal["draft", "standard", "high"] = "standard"
    hyperframes_default_fps: int = 30
    cors_origins: str = "http://localhost:5173"

    gemini_api_key: str = ""
    gemini_image_model: str = "gemini-3.1-flash-image-preview"
    dashscope_api_key: str = ""
    bailian_image_model: str = "wanx2.1-t2i-turbo"
    sd_api_base: str = "http://localhost:7860"
    sd_default_sampler: str = "DPM++ 2M Karras"
    sd_default_steps: int = 28
    ai_html_api_key: str = ""
    ai_html_api_base: str = "https://api.openai.com/v1"
    ai_html_model: str = "gpt-4.1"
    video_api_key: str = ""
    video_api_base: str = ""
    video_provider: str = ""
    video_model: str = ""

    @property
    def resolved_projects_dir(self) -> Path:
        return self._resolve(self.studio_projects_dir)

    @property
    def resolved_edge_tts_dir(self) -> Path:
        return self._resolve(self.edge_tts_scripts_dir)

    @property
    def resolved_hyperframes_repo_dir(self) -> Path:
        return self._resolve(self.hyperframes_repo_dir)

    @property
    def resolved_frontend_dist_dir(self) -> Path:
        return self._resolve(self.frontend_dist_dir)

    @property
    def cors_origin_list(self) -> list[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]

    def _resolve(self, path: Path) -> Path:
        if path.is_absolute():
            return path
        return (self.app_root / path).resolve()


@lru_cache
def get_settings() -> AppSettings:
    return AppSettings(_env_file=settings_env_file())
