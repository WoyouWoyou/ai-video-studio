from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class StudioError(Exception):
    status_code = 400
    error_code = "studio_error"

    def __init__(self, message: str, detail: object | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.detail = detail


class NotFoundError(StudioError):
    status_code = 404
    error_code = "not_found"


class ProviderUnavailableError(StudioError):
    status_code = 503
    error_code = "provider_unavailable"


class RenderError(StudioError):
    status_code = 500
    error_code = "render_failed"


def install_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(StudioError)
    async def studio_error_handler(_: Request, exc: StudioError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"error_code": exc.error_code, "message": exc.message, "detail": exc.detail},
        )
