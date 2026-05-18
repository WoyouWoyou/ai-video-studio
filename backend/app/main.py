from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api import export, html_render, image, overlays, projects, providers, scenes, script, settings as settings_api, subtitles, timing, tts, uploads
from app.core.errors import install_error_handlers
from app.settings import get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title="AI Video Studio API", version="0.1.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    install_error_handlers(app)
    settings.resolved_projects_dir.mkdir(parents=True, exist_ok=True)
    app.mount("/static/projects", StaticFiles(directory=settings.resolved_projects_dir), name="projects-static")
    for router in [
        projects.router,
        settings_api.router,
        scenes.router,
        providers.router,
        script.router,
        timing.router,
        html_render.router,
        tts.router,
        image.router,
        subtitles.router,
        overlays.router,
        uploads.router,
        export.router,
    ]:
        app.include_router(router)

    @app.get("/api/health")
    def health():
        return {"ok": True}

    return app


app = create_app()
