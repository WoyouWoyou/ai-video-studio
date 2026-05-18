from fastapi import APIRouter, Depends, Response

from app.core.plan_schema import MgOverlay
from app.deps import get_scene_service
from app.services.scene_service import SceneService

router = APIRouter(prefix="/api/projects/{pid}/scenes/{sid}/overlays", tags=["overlays"])


@router.post("", response_model=MgOverlay)
def create_overlay(pid: str, sid: str, overlay: MgOverlay, scenes: SceneService = Depends(get_scene_service)):
    return scenes.create_overlay(pid, sid, overlay)


@router.put("/{oid}", response_model=MgOverlay)
def update_overlay(pid: str, sid: str, oid: str, overlay: MgOverlay, scenes: SceneService = Depends(get_scene_service)):
    return scenes.update_overlay(pid, sid, oid, overlay)


@router.delete("/{oid}", status_code=204)
def delete_overlay(pid: str, sid: str, oid: str, scenes: SceneService = Depends(get_scene_service)):
    scenes.delete_overlay(pid, sid, oid)
    return Response(status_code=204)
