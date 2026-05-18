from fastapi import APIRouter, Depends

from app.core.plan_store import PlanStore
from app.core.subtitle_segments import build_narration_segments
from app.core.timing import resolve_timeline
from app.deps import get_plan_store
from app.core.errors import NotFoundError

router = APIRouter(prefix="/api/projects/{pid}/scenes/{sid}/subtitles", tags=["subtitles"])


@router.post("/refresh")
def refresh_subtitles(pid: str, sid: str, store: PlanStore = Depends(get_plan_store)):
    plan = store.load(pid)
    scene = next((item for item in plan.scenes if item.scene_id == sid), None)
    if scene is None:
        raise NotFoundError(f"Scene {sid} not found")
    scene.narration_segments = build_narration_segments(scene.narration_text, scene.audio.duration_seconds or scene.scene_duration_seconds)
    plan = resolve_timeline(plan)
    store.save(pid, plan)
    scene = next(item for item in plan.scenes if item.scene_id == sid)
    return {"narration_segments": scene.narration_segments, "word_timestamps": scene.audio.word_timestamps}
