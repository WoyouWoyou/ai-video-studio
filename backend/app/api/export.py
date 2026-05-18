from fastapi import APIRouter, BackgroundTasks, Depends

from app.core.errors import NotFoundError, ProviderUnavailableError
from app.core.plan_store import PlanStore
from app.deps import get_html_registry, get_plan_store
from app.exporter.hyperframes_runner import HyperframesRunner
from app.exporter.jobs_store import JobsStore
from app.exporter.runner import ExportRunner
from app.exporter.v11_bridge import V11Bridge
from app.models.api_dto import ExportRequest
from app.settings import get_settings

router = APIRouter(tags=["export"])


@router.post("/api/projects/{pid}/export")
def submit_export(pid: str, payload: ExportRequest, background_tasks: BackgroundTasks, store: PlanStore = Depends(get_plan_store), html=Depends(get_html_registry)):
    hyperframes = HyperframesRunner(get_settings())
    if not hyperframes.is_available():
        raise ProviderUnavailableError("HyperFrames dependencies are not available")
    runner = ExportRunner(store, V11Bridge(html), hyperframes)
    job = runner.submit(pid, payload.scene_ids, payload.quality)
    background_tasks.add_task(runner.run, job.job_id, payload.scene_ids, payload.quality)
    return {"job_id": job.job_id}


@router.get("/api/jobs/{job_id}")
def get_job(job_id: str, store: PlanStore = Depends(get_plan_store)):
    for project in store.base_dir.iterdir():
        path = project / "jobs" / f"{job_id}.json"
        if path.exists():
            job = JobsStore(project).load(job_id)
            if job.output_path:
                job.output_path = f"/static/projects/{job.project_id}/{job.output_path}"
            return job
    raise NotFoundError(f"Job {job_id} not found")
