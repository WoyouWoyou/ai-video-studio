from __future__ import annotations

import math
import re

from app.core.plan_schema import NarrationSegment


def build_narration_segments(text: str, duration_seconds: float | None = None) -> list[NarrationSegment]:
    clean = " ".join(text.split()).strip()
    if not clean:
        return []
    chunks = split_text(clean, target_count=target_segment_count(clean, duration_seconds))
    duration = max(float(duration_seconds or estimate_duration(clean)), 1.2)
    weights = [max(len(chunk.replace(" ", "")), 1) for chunk in chunks]
    total = sum(weights) or 1
    cursor = 0.0
    segments: list[NarrationSegment] = []
    for index, chunk in enumerate(chunks, start=1):
        segments.append(
            NarrationSegment(
                segment_id=f"seg_{index}",
                headline=make_headline(chunk, index),
                voiceover_text=chunk,
                start_seconds=round(cursor, 3),
            )
        )
        cursor += duration * (weights[index - 1] / total)
    return segments


def target_segment_count(text: str, duration_seconds: float | None) -> int:
    clean_len = len(text.replace(" ", ""))
    by_duration = math.ceil(float(duration_seconds or estimate_duration(text)) / 3.2)
    by_text = math.ceil(clean_len / 30)
    return max(1, min(12, max(by_duration, by_text)))


def split_text(text: str, target_count: int) -> list[str]:
    sentences = [item.strip() for item in re.split(r"(?<=[。！？!?；;])", text) if item.strip()]
    if not sentences:
        sentences = [text]
    chunks: list[str] = []
    max_chars = max(18, math.ceil(len(text.replace(" ", "")) / max(target_count, 1)))
    current = ""
    for sentence in sentences:
        if len(sentence.replace(" ", "")) > max_chars * 1.55:
            if current:
                chunks.append(current)
                current = ""
            chunks.extend(split_long_sentence(sentence, max_chars))
            continue
        candidate = f"{current}{sentence}" if current else sentence
        if current and len(candidate.replace(" ", "")) > max_chars:
            chunks.append(current)
            current = sentence
        else:
            current = candidate
    if current:
        chunks.append(current)
    return rebalance_chunks(chunks, target_count)


def split_long_sentence(sentence: str, max_chars: int) -> list[str]:
    parts = [item.strip() for item in re.split(r"(?<=[，、,])", sentence) if item.strip()]
    if len(parts) <= 1:
        return [sentence[index : index + max_chars] for index in range(0, len(sentence), max_chars)]
    chunks: list[str] = []
    current = ""
    for part in parts:
        candidate = f"{current}{part}" if current else part
        if current and len(candidate.replace(" ", "")) > max_chars:
            chunks.append(current)
            current = part
        else:
            current = candidate
    if current:
        chunks.append(current)
    return chunks


def rebalance_chunks(chunks: list[str], target_count: int) -> list[str]:
    balanced = [chunk for chunk in chunks if chunk.strip()]
    while len(balanced) < target_count:
        longest_index = max(range(len(balanced)), key=lambda index: len(balanced[index]))
        longest = balanced[longest_index]
        if len(longest) < 24:
            break
        middle = len(longest) // 2
        split_at = max(longest.rfind("，", 0, middle), longest.rfind(",", 0, middle), longest.rfind("、", 0, middle))
        if split_at < 8:
            split_at = middle
        left = longest[: split_at + 1].strip()
        right = longest[split_at + 1 :].strip()
        if not left or not right:
            break
        balanced[longest_index : longest_index + 1] = [left, right]
    return balanced


def make_headline(text: str, index: int) -> str:
    compact = re.sub(r"[，。！？!?；;、,\s]+", "", text)
    return compact[:10] or f"字幕 {index:02d}"


def estimate_duration(text: str) -> float:
    return max(3.0, len(text.replace(" ", "")) / 6.0)
