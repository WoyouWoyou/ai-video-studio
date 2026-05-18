from fastapi import APIRouter, Depends

from app.deps import get_image_registry, get_media_service
from app.models.api_dto import ImageRequest
from app.services.media_service import MediaService

router = APIRouter(prefix="/api/projects/{pid}/scenes/{sid}/image", tags=["image"])


@router.post("")
async def generate_image(pid: str, sid: str, payload: ImageRequest, service: MediaService = Depends(get_media_service), registry=Depends(get_image_registry)):
    return await service.generate_image(pid, sid, payload, registry)
