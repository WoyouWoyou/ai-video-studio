from __future__ import annotations

from copy import deepcopy

from app.core.plan_schema import MgOverlay, NarrationSegment, Plan


def segment_weight(text: str) -> int:
    return max(len("".join(text.split())), 12)


def resolve_timeline(plan: Plan) -> Plan:
    resolved = deepcopy(plan)
    settings = resolved.global_settings
    cursor = 0.0

    for scene in resolved.scenes:
        duration = max(float(scene.audio.duration_seconds or scene.scene_duration_seconds or 3.0), 1.2)
        scene.scene_start_seconds = round(cursor, 3)
        scene.scene_duration_seconds = round(duration, 3)
        cursor += duration

        segments = scene.narration_segments
        if not segments and scene.narration_text.strip():
            segments.append(
                NarrationSegment(segment_id="seg_1", voiceover_text=scene.narration_text.strip(), start_seconds=0)
            )

        usable = max(duration - settings.segment_intro_seconds - settings.segment_outro_seconds, 1.0)
        total_weight = sum(segment_weight(segment.voiceover_text) for segment in segments) or 1
        inner_cursor = settings.segment_intro_seconds
        for index, segment in enumerate(segments):
            segment.start_seconds = round(inner_cursor, 3)
            if index < len(segments) - 1:
                inner_cursor += usable * (segment_weight(segment.voiceover_text) / total_weight)

        segment_map = {segment.segment_id: segment for segment in segments}
        for overlay in scene.mg_overlays:
            _resolve_overlay(overlay, segment_map, duration, settings.reveal_lead_seconds)

    settings.total_duration_seconds = round(cursor, 3)
    return resolved


def _resolve_overlay(overlay: MgOverlay, segment_map: dict, duration: float, reveal_lead: float) -> None:
    if overlay.segment_id and overlay.segment_id in segment_map:
        local_start = float(segment_map[overlay.segment_id].start_seconds or 0)
        reveal = max(0.0, local_start - reveal_lead)
    else:
        reveal = max(0.0, float(overlay.reveal_at_seconds or 0))
    overlay.reveal_at_seconds = round(reveal, 3)
    if overlay.duration_seconds is None:
        overlay.exit_at_seconds = round(duration, 3)
    else:
        overlay.exit_at_seconds = round(min(duration, reveal + overlay.duration_seconds), 3)
