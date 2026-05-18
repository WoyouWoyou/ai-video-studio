from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel


class JobState(BaseModel):
    job_id: str
    project_id: str
    job_type: str = "export"
    status: Literal["pending", "running", "success", "failed"] = "pending"
    progress: int = 0
    message: str = ""
    output_path: str | None = None
    log_tail: str = ""
    created_at: datetime = datetime.now(timezone.utc)
    updated_at: datetime = datetime.now(timezone.utc)
