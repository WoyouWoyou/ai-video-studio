from __future__ import annotations

import json
import os
import shutil
from datetime import timezone
from pathlib import Path

from app.core.ids import new_overlay_id, new_project_id, new_scene_id
from app.core.plan_schema import (
    Background,
    GlobalSettings,
    MgOverlay,
    MgOverlayContent,
    NarrationSegment,
    Plan,
    ProjectSummary,
    Resolution,
    Scene,
    utc_now,
)
from app.core.timing import resolve_timeline
from app.core.errors import NotFoundError


class PlanStore:
    def __init__(self, base_dir: Path) -> None:
        self.base_dir = base_dir.resolve()
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def list_projects(self) -> list[ProjectSummary]:
        summaries: list[ProjectSummary] = []
        for plan_path in sorted(self.base_dir.glob("*/plan.json")):
            try:
                plan = self._read_plan(plan_path)
            except Exception:
                continue
            summaries.append(
                ProjectSummary(
                    project_id=plan.global_settings.project_id,
                    project_name=plan.global_settings.project_name,
                    updated_at=plan.global_settings.updated_at,
                    scene_count=len(plan.scenes),
                    total_duration_seconds=plan.global_settings.total_duration_seconds,
                )
            )
        return sorted(summaries, key=lambda item: item.updated_at, reverse=True)

    def create_project(self, name: str, video_format: str = "horizontal") -> Plan:
        pid = new_project_id()
        resolution = Resolution(width=1080, height=1920) if video_format == "vertical" else Resolution()
        aspect_ratio = "9:16" if video_format == "vertical" else "16:9"
        settings = GlobalSettings(
            project_name=name.strip() or "Untitled video",
            project_id=pid,
            composition_id=f"studio-{pid}",
            video_format=video_format,  # type: ignore[arg-type]
            aspect_ratio=aspect_ratio,  # type: ignore[arg-type]
            resolution=resolution,
        )
        scene = self.create_blank_scene("分镜 01")
        scene.page_label = "分镜01"
        plan = resolve_timeline(Plan(global_settings=settings, scenes=[scene]))
        self.save(pid, plan)
        return plan

    def create_blank_scene(self, title: str = "新分镜") -> Scene:
        sid = new_scene_id()
        return Scene(
            scene_id=sid,
            scene_title=title,
            scene_kicker="AI Video Studio",
            scene_summary="编辑这个分镜的背景、口播、字幕和 MG 动画。",
            page_label=title,
            background=Background(),
            narration_text="这里是一段新的口播文本。你可以在右侧调整配音、字幕和画面。",
            narration_segments=[
                NarrationSegment(
                    segment_id="seg_1",
                    headline="开场",
                    voiceover_text="这里是一段新的口播文本。",
                ),
                NarrationSegment(
                    segment_id="seg_2",
                    headline="补充",
                    voiceover_text="你可以在右侧调整配音、字幕和画面。",
                ),
            ],
            mg_overlays=[
                MgOverlay(
                    overlay_id=new_overlay_id(),
                    type="lower-third",
                    segment_id="seg_1",
                    content=MgOverlayContent(title=title, body="半透明 MG 标题卡"),
                )
            ],
        )

    def load(self, pid: str) -> Plan:
        return self._read_plan(self._plan_path(pid))

    def save(self, pid: str, plan: Plan) -> Plan:
        project_dir = self.project_dir(pid)
        project_dir.mkdir(parents=True, exist_ok=True)
        for sub in ["assets/audio", "assets/images", "assets/html", "assets/uploads", "exports", "jobs"]:
            (project_dir / sub).mkdir(parents=True, exist_ok=True)
        plan.global_settings.updated_at = utc_now()
        path = project_dir / "plan.json"
        tmp = path.with_suffix(".json.tmp")
        tmp.write_text(plan.model_dump_json(indent=2), encoding="utf-8")
        os.replace(tmp, path)
        return plan

    def delete(self, pid: str) -> None:
        project_dir = self.project_dir(pid)
        if not project_dir.exists():
            raise NotFoundError(f"Project {pid} not found")
        shutil.rmtree(project_dir)

    def project_dir(self, pid: str) -> Path:
        return self.base_dir / pid

    def asset_url(self, pid: str, rel_path: str) -> str:
        return f"/static/projects/{pid}/{rel_path.strip('/')}"

    def _plan_path(self, pid: str) -> Path:
        path = self.project_dir(pid) / "plan.json"
        if not path.exists() and self.project_dir(pid).exists():
            raise NotFoundError(f"plan.json for {pid} not found")
        if not path.exists():
            raise NotFoundError(f"Project {pid} not found")
        return path

    def _read_plan(self, path: Path) -> Plan:
        data = json.loads(path.read_text(encoding="utf-8"))
        return Plan.model_validate(data)
