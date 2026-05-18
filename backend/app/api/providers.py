from fastapi import APIRouter, Depends

from app.capabilities import CapabilityRegistry
from app.deps import get_capability_registry

router = APIRouter(prefix="/api/providers", tags=["providers"])


@router.get("")
def providers(capabilities: CapabilityRegistry = Depends(get_capability_registry)):
    return capabilities.statuses()
