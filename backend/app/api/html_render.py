from fastapi import APIRouter, Depends

from app.deps import get_ai_html_generator, get_html_registry, get_media_service
from app.models.api_dto import AiHtmlRequest, HtmlRequest
from app.services.media_service import MediaService

router = APIRouter(prefix="/api/projects/{pid}/scenes/{sid}/html", tags=["html"])


@router.post("")
def render_html(pid: str, sid: str, payload: HtmlRequest, service: MediaService = Depends(get_media_service), registry=Depends(get_html_registry)):
    return service.render_html(pid, sid, payload, registry)


@router.get("")
def get_html(pid: str, sid: str, service: MediaService = Depends(get_media_service)):
    return service.get_html(pid, sid)


@router.post("/ai")
async def generate_ai_html(
    pid: str,
    sid: str,
    payload: AiHtmlRequest,
    service: MediaService = Depends(get_media_service),
    generator=Depends(get_ai_html_generator),
):
    return await service.generate_ai_html(pid, sid, payload, generator)
