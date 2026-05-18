from fastapi import APIRouter, Depends, Response

from app.core.plan_schema import Scene
from app.deps import get_scene_service, get_script_service
from app.models.api_dto import AddSceneRequest, ReorderScenesRequest, SceneAiDraftRequest
from app.services.scene_service import SceneService
from app.services.script_service import ScriptService

router = APIRouter(prefix="/api/projects/{pid}/scenes", tags=["scenes"])


@router.post("", response_model=Scene)
def add_scene(pid: str, payload: AddSceneRequest, scenes: SceneService = Depends(get_scene_service)):
    return scenes.add_scene(pid, payload.after_scene_id)


@router.put("/{sid}", response_model=Scene)
def update_scene(pid: str, sid: str, scene: Scene, scenes: SceneService = Depends(get_scene_service)):
    return scenes.update_scene(pid, sid, scene)


@router.delete("/{sid}", status_code=204)
def delete_scene(pid: str, sid: str, scenes: SceneService = Depends(get_scene_service)):
    scenes.delete_scene(pid, sid)
    return Response(status_code=204)


@router.post("/{sid}/duplicate", response_model=Scene)
def duplicate_scene(pid: str, sid: str, scenes: SceneService = Depends(get_scene_service)):
    return scenes.duplicate_scene(pid, sid)


@router.post("/{sid}/ai-draft")
async def draft_scene_ai(
    pid: str,
    sid: str,
    payload: SceneAiDraftRequest,
    scripts: ScriptService = Depends(get_script_service),
):
    return await scripts.draft_scene(pid, sid, payload)


@router.post("/reorder")
def reorder_scenes(pid: str, payload: ReorderScenesRequest, scenes: SceneService = Depends(get_scene_service)):
    return scenes.reorder_scenes(pid, payload.order)
