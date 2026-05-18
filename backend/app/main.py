from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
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

    frontend_dist_dir = settings.resolved_frontend_dist_dir
    frontend_index = frontend_dist_dir / "index.html"
    if frontend_index.exists():
        frontend_assets_dir = frontend_dist_dir / "assets"
        if frontend_assets_dir.exists():
            app.mount("/assets", StaticFiles(directory=frontend_assets_dir), name="frontend-assets")

        @app.get("/", include_in_schema=False)
        def frontend_root():
            return FileResponse(frontend_index)

        @app.get("/{full_path:path}", include_in_schema=False)
        def frontend_spa_fallback(full_path: str):
            if full_path.startswith(("api/", "static/", "assets/")):
                raise HTTPException(status_code=404)
            return FileResponse(frontend_index)

    return app


app = create_app()
