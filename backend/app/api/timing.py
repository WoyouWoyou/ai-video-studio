from fastapi import APIRouter, Depends

from app.core.plan_schema import Plan
from app.core.plan_store import PlanStore
from app.core.timing import resolve_timeline
from app.deps import get_plan_store

router = APIRouter(prefix="/api/projects/{pid}/timing", tags=["timing"])


@router.post("/resolve", response_model=Plan)
def resolve(pid: str, store: PlanStore = Depends(get_plan_store)):
    plan = resolve_timeline(store.load(pid))
    return store.save(pid, plan)

