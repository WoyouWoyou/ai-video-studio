from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, UploadFile

from app.core.plan_store import PlanStore
from app.deps import get_plan_store

router = APIRouter(prefix="/api/projects/{pid}/upload", tags=["uploads"])


@router.post("")
async def upload(pid: str, kind: str = Form("uploads"), file: UploadFile = File(...), store: PlanStore = Depends(get_plan_store)):
    safe_name = Path(file.filename or "upload.bin").name
    rel_path = f"assets/{kind}/{safe_name}"
    out = store.project_dir(pid) / rel_path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(await file.read())
    return {"asset_path": rel_path, "url": store.asset_url(pid, rel_path), "mime": file.content_type, "size": out.stat().st_size}

