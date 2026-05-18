from __future__ import annotations

from app.core.plan_store import PlanStore
from app.core.timing import resolve_timeline
from app.exporter.hyperframes_runner import HyperframesRunner
from app.exporter.jobs_store import JobsStore
from app.exporter.v11_bridge import V11Bridge
from app.jobs.runner import ProjectJobRunner
from app.models.jobs import JobState


class ExportRunner(ProjectJobRunner):
    job_type = "export"

    def __init__(self, store: PlanStore, bridge: V11Bridge, hyperframes: HyperframesRunner) -> None:
        super().__init__(store)
        self.bridge = bridge
        self.hyperframes = hyperframes

    def submit(self, pid: str, scene_ids: list[str] | None, quality: str) -> JobState:
        return super().submit(pid, "Queued")

    async def run(self, job_id: str, scene_ids: list[str] | None, quality: str) -> None:
        project_dir = self.store.project_dir(self.pid_from_job_id(job_id))
        jobs = JobsStore(project_dir)
        job = jobs.load(job_id)
        try:
            job.status = "running"
            job.message = "Materializing HyperFrames project"
            jobs.save(job)
            plan = resolve_timeline(self.store.load(job.project_id))
            if scene_ids:
                plan.scenes = [scene for scene in plan.scenes if scene.scene_id in scene_ids]
                plan = resolve_timeline(plan)
            export_dir = project_dir / "exports" / f"{job_id}_hyperframes"
            self.bridge.materialize_export_project(plan, project_dir, export_dir)
            output_mp4 = project_dir / "exports" / f"{job_id}.mp4"

            def on_progress(progress: int, line: str) -> None:
                job.progress = max(job.progress, progress)
                job.message = line or "Rendering"
                jobs.append_log(job, line)

            await self.hyperframes.render(export_dir, output_mp4, plan.global_settings.fps, quality, on_progress)
            job.status = "success"
            job.progress = 100
            job.message = "Export complete"
            job.output_path = f"exports/{job_id}.mp4"
            jobs.save(job)
        except Exception as exc:
            job.status = "failed"
            job.message = str(exc)
            jobs.append_log(job, str(exc))
            jobs.save(job)
