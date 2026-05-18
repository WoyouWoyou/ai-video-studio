from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path

from app.models.jobs import JobState


class JobsStore:
    def __init__(self, project_dir: Path) -> None:
        self.jobs_dir = project_dir / "jobs"
        self.jobs_dir.mkdir(parents=True, exist_ok=True)

    def save(self, job: JobState) -> JobState:
        job.updated_at = datetime.now(timezone.utc)
        job.message = clean_log_text(job.message)
        job.log_tail = clean_log_text(job.log_tail)
        (self.jobs_dir / f"{job.job_id}.json").write_text(job.model_dump_json(indent=2), encoding="utf-8")
        return job

    def load(self, job_id: str) -> JobState:
        job = JobState.model_validate_json((self.jobs_dir / f"{job_id}.json").read_text(encoding="utf-8"))
        job.message = clean_log_text(job.message)
        job.log_tail = clean_log_text(job.log_tail)
        return job

    def append_log(self, job: JobState, text: str) -> JobState:
        self.jobs_dir.mkdir(parents=True, exist_ok=True)
        log_path = self.jobs_dir / f"{job.job_id}.log"
        text = clean_log_text(text)
        with log_path.open("a", encoding="utf-8") as handle:
            handle.write(text)
            if not text.endswith("\n"):
                handle.write("\n")
        job.log_tail = "\n".join(log_path.read_text(encoding="utf-8").splitlines()[-40:])
        return self.save(job)


ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]")
CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def clean_log_text(text: str) -> str:
    text = ANSI_RE.sub("", text or "")
    text = text.replace("\r", "\n")
    return CONTROL_RE.sub("", text)
