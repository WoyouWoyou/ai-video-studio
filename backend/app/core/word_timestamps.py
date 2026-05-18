from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.core.plan_schema import WordTimestamp


def parse_edge_subtitles(path: Path) -> list[WordTimestamp]:
    if not path.exists():
        return []
    raw = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(raw, dict):
        items = raw.get("words") or raw.get("WordBoundary") or raw.get("events") or []
    else:
        items = raw

    words: list[WordTimestamp] = []
    for item in items:
        parsed = _parse_item(item)
        if parsed:
            words.append(parsed)
    return words


def _parse_item(item: dict[str, Any]) -> WordTimestamp | None:
    text = str(item.get("text") or item.get("word") or item.get("Text") or "").strip()
    if not text:
        return None
    start = item.get("start") or item.get("offset") or item.get("Offset") or item.get("start_seconds") or 0
    end = item.get("end") or item.get("duration") or item.get("Duration") or item.get("end_seconds")
    start_f = _to_seconds(start)
    if end is None:
        end_f = start_f + 0.25
    elif "duration" in item or "Duration" in item:
        end_f = start_f + _to_seconds(end)
    else:
        end_f = _to_seconds(end)
    return WordTimestamp(text=text, start=round(start_f, 3), end=round(max(end_f, start_f + 0.05), 3))


def _to_seconds(value: Any) -> float:
    if isinstance(value, (int, float)):
        number = float(value)
        return number / 10_000_000 if number > 100_000 else number
    text = str(value)
    if ":" in text:
        parts = [float(part) for part in text.split(":")]
        if len(parts) == 3:
            return parts[0] * 3600 + parts[1] * 60 + parts[2]
    return float(text or 0)

