#!/usr/bin/env python3
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.core.plan_store import PlanStore

if __name__ == "__main__":
    store = PlanStore(ROOT / "studio-projects")
    plan = store.create_project("AI Video Studio Demo", "horizontal")
    print(plan.global_settings.project_id)

