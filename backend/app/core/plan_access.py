from __future__ import annotations

from app.core.errors import NotFoundError
from app.core.plan_schema import Plan, Scene


def find_scene(plan: Plan, sid: str) -> Scene | None:
    return next((scene for scene in plan.scenes if scene.scene_id == sid), None)


def require_scene(plan: Plan, sid: str) -> Scene:
    scene = find_scene(plan, sid)
    if scene is None:
        raise NotFoundError(f"Scene {sid} not found")
    return scene
