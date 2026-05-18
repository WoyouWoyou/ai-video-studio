from __future__ import annotations

from fastapi import APIRouter, Depends

from app.core.plan_schema import Plan
from app.deps import get_script_service
from app.models.api_dto import ScriptImportRequest, ScriptReviewApproveRequest
from app.services.script_service import ScriptService

router = APIRouter(prefix="/api/projects/{pid}/script", tags=["script"])


@router.post("/import", response_model=Plan)
async def import_script(
    pid: str,
    payload: ScriptImportRequest,
    scripts: ScriptService = Depends(get_script_service),
):
    return await scripts.import_script(pid, payload)


@router.post("/review/approve", response_model=Plan)
def approve_script_review(pid: str, payload: ScriptReviewApproveRequest, scripts: ScriptService = Depends(get_script_service)):
    return scripts.approve_review(pid, payload)


@router.delete("/review", response_model=Plan)
def discard_script_review(pid: str, scripts: ScriptService = Depends(get_script_service)):
    return scripts.discard_review(pid)
