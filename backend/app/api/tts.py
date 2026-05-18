from fastapi import APIRouter, Depends

from app.deps import get_media_service, get_tts_registry
from app.models.api_dto import TtsRequest
from app.services.media_service import MediaService

router = APIRouter(prefix="/api/projects/{pid}/scenes/{sid}/tts", tags=["tts"])


@router.post("")
def synthesize(pid: str, sid: str, payload: TtsRequest, service: MediaService = Depends(get_media_service), registry=Depends(get_tts_registry)):
    return service.synthesize_tts(pid, sid, payload, registry)
