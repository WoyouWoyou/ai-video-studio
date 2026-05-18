from __future__ import annotations

from abc import ABC, abstractmethod

from app.core.ids import new_job_id
from app.core.plan_store import PlanStore
from app.exporter.jobs_store import JobsStore
from app.models.jobs import JobState


class ProjectJobRunner(ABC):
    job_type = "generic"

    def __init__(self, store: PlanStore) -> None:
        self.store = store

    def submit(self, pid: str, message: str = "Queued") -> JobState:
        job = JobState(job_id=new_job_id(), project_id=pid, job_type=self.job_type, status="pending", message=message)
        JobsStore(self.store.project_dir(pid)).save(job)
        return job

    @abstractmethod
    async def run(self, job_id: str, *args, **kwargs) -> None:
        raise NotImplementedError

    def pid_from_job_id(self, job_id: str) -> str:
        for project in self.store.base_dir.iterdir():
            if (project / "jobs" / f"{job_id}.json").exists():
                return project.name
        raise FileNotFoundError(job_id)
