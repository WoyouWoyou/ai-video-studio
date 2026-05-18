from __future__ import annotations

from copy import deepcopy

from app.core.errors import NotFoundError
from app.core.ids import new_overlay_id, new_scene_id
from app.core.plan_access import require_scene
from app.core.plan_schema import MgOverlay, Plan, Scene
from app.core.plan_store import PlanStore
from app.core.timing import resolve_timeline


class SceneService:
    def __init__(self, store: PlanStore) -> None:
        self.store = store

    def add_scene(self, pid: str, after_scene_id: str | None = None) -> Scene:
        plan = self.store.load(pid)
        scene = self.store.create_blank_scene(f"分镜 {len(plan.scenes) + 1:02d}")
        if after_scene_id:
            index = next((i for i, item in enumerate(plan.scenes) if item.scene_id == after_scene_id), len(plan.scenes) - 1)
            plan.scenes.insert(index + 1, scene)
        else:
            plan.scenes.append(scene)
        self.store.save(pid, resolve_timeline(plan))
        return scene

    def update_scene(self, pid: str, sid: str, scene: Scene) -> Scene:
        plan = self.store.load(pid)
        for index, item in enumerate(plan.scenes):
            if item.scene_id == sid:
                plan.scenes[index] = scene
                self.store.save(pid, resolve_timeline(plan))
                return scene
        raise NotFoundError(f"Scene {sid} not found")

    def delete_scene(self, pid: str, sid: str) -> None:
        plan = self.store.load(pid)
        plan.scenes = [scene for scene in plan.scenes if scene.scene_id != sid]
        self.store.save(pid, resolve_timeline(plan))

    def duplicate_scene(self, pid: str, sid: str) -> Scene:
        plan = self.store.load(pid)
        for index, item in enumerate(plan.scenes):
            if item.scene_id == sid:
                clone = deepcopy(item)
                clone.scene_id = new_scene_id()
                clone.scene_title = f"{item.scene_title} 副本"
                plan.scenes.insert(index + 1, clone)
                self.store.save(pid, resolve_timeline(plan))
                return clone
        raise NotFoundError(f"Scene {sid} not found")

    def reorder_scenes(self, pid: str, order: list[str]) -> Plan:
        plan = self.store.load(pid)
        by_id = {scene.scene_id: scene for scene in plan.scenes}
        plan.scenes = [by_id[sid] for sid in order if sid in by_id]
        return self.store.save(pid, resolve_timeline(plan))

    def create_overlay(self, pid: str, sid: str, overlay: MgOverlay) -> MgOverlay:
        plan = self.store.load(pid)
        scene = require_scene(plan, sid)
        overlay.overlay_id = overlay.overlay_id or new_overlay_id()
        scene.mg_overlays.append(overlay)
        self.store.save(pid, resolve_timeline(plan))
        return overlay

    def update_overlay(self, pid: str, sid: str, oid: str, overlay: MgOverlay) -> MgOverlay:
        plan = self.store.load(pid)
        scene = require_scene(plan, sid)
        for index, item in enumerate(scene.mg_overlays):
            if item.overlay_id == oid:
                scene.mg_overlays[index] = overlay
                self.store.save(pid, resolve_timeline(plan))
                return overlay
        raise NotFoundError(f"Overlay {oid} not found")

    def delete_overlay(self, pid: str, sid: str, oid: str) -> None:
        plan = self.store.load(pid)
        scene = require_scene(plan, sid)
        scene.mg_overlays = [item for item in scene.mg_overlays if item.overlay_id != oid]
        self.store.save(pid, resolve_timeline(plan))
