from fastapi import APIRouter, Depends, Response

from app.core.plan_schema import Plan, ProjectSummary
from app.core.plan_store import PlanStore
from app.deps import get_plan_store
from app.models.api_dto import CreateProjectRequest

router = APIRouter(prefix="/api/projects", tags=["projects"])


@router.get("", response_model=list[ProjectSummary])
def list_projects(store: PlanStore = Depends(get_plan_store)):
    return store.list_projects()


@router.post("", response_model=Plan)
def create_project(payload: CreateProjectRequest, store: PlanStore = Depends(get_plan_store)):
    return store.create_project(payload.project_name, payload.video_format)


@router.get("/{pid}", response_model=Plan)
def get_project(pid: str, store: PlanStore = Depends(get_plan_store)):
    return store.load(pid)


@router.put("/{pid}", response_model=Plan)
def save_project(pid: str, plan: Plan, store: PlanStore = Depends(get_plan_store)):
    return store.save(pid, plan)


@router.patch("/{pid}", response_model=Plan)
def patch_project(pid: str, patch: dict, store: PlanStore = Depends(get_plan_store)):
    plan = store.load(pid)
    data = plan.model_dump()
    data.update(patch)
    updated = Plan.model_validate(data)
    return store.save(pid, updated)


@router.delete("/{pid}", status_code=204)
def delete_project(pid: str, store: PlanStore = Depends(get_plan_store)):
    store.delete(pid)
    return Response(status_code=204)

