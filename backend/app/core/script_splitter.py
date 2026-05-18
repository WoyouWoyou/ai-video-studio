from __future__ import annotations

import re
from uuid import uuid4

from app.core.ids import new_overlay_id, new_scene_id
from app.core.plan_schema import (
    Background,
    HtmlBackground,
    MgOverlay,
    MgOverlayContent,
    NarrationSegment,
    Plan,
    Scene,
    ScriptReviewDraft,
    ScriptReviewScene,
    TtsConfig,
)
from app.core.timing import resolve_timeline


def split_script_into_plan(plan: Plan, script: str, replace: bool = True) -> Plan:
    chunks = split_script(script)
    scenes = [build_scene(index, chunk) for index, chunk in enumerate(chunks, start=1)]
    return scenes_into_plan(plan, scenes, replace)


def ai_specs_into_plan(plan: Plan, specs: list[dict], replace: bool = True) -> Plan:
    scenes = [build_scene_from_spec(index, spec) for index, spec in enumerate(specs, start=1)]
    return scenes_into_plan(plan, scenes, replace)


def draft_into_plan(plan: Plan, draft: ScriptReviewDraft) -> Plan:
    specs = [
        {
            "title": item.title,
            "kicker": item.kicker,
            "summary": item.summary,
            "source_material": item.source_material,
            "narration_text": item.narration_text,
            "target_duration_seconds": item.target_duration_seconds,
            "segments": item.segments,
            "information_pool": item.information_pool,
            "presentation_plan": item.presentation_plan,
            "html_layout": item.html_layout,
            "html_direction": item.html_direction,
            "mg_title": item.mg_title,
            "mg_body": item.mg_body,
        }
        for item in draft.scenes
    ]
    updated = ai_specs_into_plan(plan, specs, draft.replace)
    updated.script_review_draft = None
    return updated


def make_script_review_draft(
    script: str,
    specs: list[dict],
    replace: bool = True,
    source: str = "ai",
    direction: str = "",
    model: str | None = None,
    theme: str = "newsroom",
) -> ScriptReviewDraft:
    scenes = [review_scene_from_spec(index, spec) for index, spec in enumerate(specs, start=1)]
    return ScriptReviewDraft(
        draft_id=f"draft_{uuid4().hex[:10]}",
        source=source,  # type: ignore[arg-type]
        replace=replace,
        script=script,
        direction=direction,
        model=model,
        theme=theme,
        outline_markdown=render_outline_markdown(scenes, theme),
        review_notes=[
            "请先审核口播是否覆盖原稿核心信息，再进入分镜生成。",
            "HTML 分镜会共享项目公共 CSS token，保证色彩和字体统一。",
            "每个分镜的内容动画应按口播时间点触发，而不是页面加载即全部播放。",
        ],
        scenes=scenes,
    )


def review_scene_from_spec(index: int, spec: dict) -> ScriptReviewScene:
    text = str(spec.get("narration_text") or spec.get("voiceover") or spec.get("script") or "").strip()
    if not text:
        text = str(spec.get("summary") or spec.get("scene_summary") or "这是一段新的口播文本。").strip()
    title = str(spec.get("title") or spec.get("scene_title") or make_title(index, text)).strip()
    summary = str(spec.get("summary") or spec.get("scene_summary") or text[:72]).strip()
    layout = str(spec.get("html_layout") or "cover")
    if layout not in {"cover", "bullets", "timeline", "comparison", "three-column", "cta", "web-chapter"}:
        layout = "web-chapter"
    raw_segments = spec.get("segments")
    segments: list[dict[str, str]] = []
    if isinstance(raw_segments, list):
        for idx, item in enumerate(raw_segments[:4], start=1):
            if isinstance(item, dict):
                part = str(item.get("voiceover_text") or item.get("text") or "").strip()
                headline = str(item.get("headline") or f"段落 {idx}").strip()
            else:
                part = str(item).strip()
                headline = f"段落 {idx}"
            if part:
                segments.append({"headline": headline, "voiceover_text": part})
    if not segments:
        segments = [{"headline": seg.headline or seg.segment_id, "voiceover_text": seg.voiceover_text} for seg in build_segments(text)]
    information_pool = stringify_list(spec.get("information_pool") or spec.get("info_pool") or spec.get("source_notes"))
    presentation_plan = stringify_list(spec.get("presentation_plan") or spec.get("development_plan") or spec.get("visual_steps"))
    source_material = str(
        spec.get("source_material")
        or spec.get("raw_material")
        or spec.get("original_material")
        or spec.get("source_excerpt")
        or summary
    ).strip()
    return ScriptReviewScene(
        index=index,
        title=title,
        kicker=str(spec.get("kicker") or "AI SCRIPT SPLIT").strip(),
        summary=summary,
        source_material=source_material,
        narration_text=text,
        target_duration_seconds=clamp_duration(spec.get("target_duration_seconds"), text),
        segments=segments,
        information_pool=information_pool,
        presentation_plan=presentation_plan,
        html_layout=layout,
        html_direction=str(spec.get("html_direction") or spec.get("visual_direction") or "").strip(),
        mg_title=str(spec.get("mg_title") or title).strip(),
        mg_body=str(spec.get("mg_body") or summary or text[:34]).strip(),
    )


def stringify_list(value: object) -> list[str]:
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()][:8]
    if isinstance(value, str) and value.strip():
        return [line.strip("- ").strip() for line in value.splitlines() if line.strip()][:8]
    return []


def render_outline_markdown(scenes: list[ScriptReviewScene], theme: str) -> str:
    total = sum(scene.target_duration_seconds for scene in scenes)
    lines = [
        "# AI Video Studio Outline",
        "",
        f"> **主题**：`{theme}`",
        f"> **总时长**：约 {total:.0f} 秒",
        f"> **分镜数**：{len(scenes)} 个",
        "",
    ]
    for scene in scenes:
        lines.extend(
            [
                f"## {scene.index}. scene-{scene.index:02d} — {scene.title}（~{scene.target_duration_seconds:.0f}s）",
                "",
                "**信息池 / 视觉方向**：",
                f"- 原始素材：{scene.source_material or scene.summary}",
                *[f"- 信息：{item}" for item in scene.information_pool],
                f"- 画面：{scene.html_direction or scene.summary}",
                f"- MG：{scene.mg_title} / {scene.mg_body}",
                "",
                "**开发计划 / 呈现内容**：",
                *[f"- {item}" for item in (scene.presentation_plan or [scene.html_direction or scene.summary])],
                "",
                "**口播**：",
                f"> {scene.narration_text}",
                "",
            ]
        )
    return "\n".join(lines)


def scenes_into_plan(plan: Plan, scenes: list[Scene], replace: bool = True) -> Plan:
    plan.scenes = scenes if replace else [*plan.scenes, *scenes]
    return resolve_timeline(plan)


def split_script(script: str, min_seconds: float = 5, max_seconds: float = 10) -> list[str]:
    clean = re.sub(r"\s+", " ", script).strip()
    if not clean:
        return []
    target_chars = int(((min_seconds + max_seconds) / 2) * 5.8)
    max_chars = int(max_seconds * 6.4)
    sentences = [item.strip() for item in re.split(r"(?<=[。！？!?；;])", clean) if item.strip()]
    if not sentences:
        sentences = [clean]
    chunks: list[str] = []
    current = ""
    for sentence in sentences:
        if current and len(current) + len(sentence) > max_chars:
            chunks.append(current.strip())
            current = sentence
        else:
            current = f"{current}{sentence}"
        if len(current) >= target_chars:
            chunks.append(current.strip())
            current = ""
    if current.strip():
        chunks.append(current.strip())
    return chunks


def build_scene(index: int, text: str) -> Scene:
    title = make_title(index, text)
    sid = new_scene_id()
    segments = build_segments(text)
    return Scene(
        scene_id=sid,
        scene_title=title,
        scene_kicker="AI SCRIPT SPLIT",
        scene_summary=text[:64],
        page_label=f"分镜{index:02d}",
        background=Background(),
        narration_text=text,
        narration_segments=segments,
        tts_config=TtsConfig(voice="zh-CN-XiaoxiaoNeural", pitch="default"),
        scene_duration_seconds=estimate_scene_duration(text),
        mg_overlays=[
            MgOverlay(
                overlay_id=new_overlay_id(),
                type="lower-third",
                segment_id=segments[0].segment_id if segments else None,
                content=MgOverlayContent(title=title, body=text[:34]),
                duration_seconds=3.2,
            )
        ],
    )


def build_scene_from_spec(index: int, spec: dict) -> Scene:
    text = str(spec.get("narration_text") or spec.get("voiceover") or spec.get("script") or "").strip()
    if not text:
        text = str(spec.get("summary") or spec.get("scene_summary") or "这是一段新的口播文本。").strip()
    title = str(spec.get("title") or spec.get("scene_title") or make_title(index, text)).strip()
    summary = str(spec.get("summary") or spec.get("scene_summary") or text[:72]).strip()
    sid = new_scene_id()
    segments = build_segments_from_spec(spec.get("segments"), text)
    html_direction = str(spec.get("html_direction") or spec.get("visual_direction") or "").strip()
    source_material = str(
        spec.get("source_material")
        or spec.get("raw_material")
        or spec.get("original_material")
        or spec.get("source_excerpt")
        or summary
    ).strip()
    information_pool = stringify_list(spec.get("information_pool") or spec.get("info_pool") or spec.get("source_notes"))
    presentation_plan = stringify_list(spec.get("presentation_plan") or spec.get("development_plan") or spec.get("visual_steps"))
    layout = str(spec.get("html_layout") or "web-chapter")
    if layout not in {"cover", "bullets", "timeline", "comparison", "three-column", "cta", "web-chapter"}:
        layout = "web-chapter"
    duration = clamp_duration(spec.get("target_duration_seconds"), text)
    overlay_title = str(spec.get("mg_title") or title).strip()
    overlay_body = str(spec.get("mg_body") or summary or text[:34]).strip()
    return Scene(
        scene_id=sid,
        scene_title=title,
        scene_kicker=str(spec.get("kicker") or "AI SCRIPT SPLIT").strip(),
        scene_summary=summary,
        page_label=f"分镜{index:02d}",
        background=Background(
            type="html",
            html=HtmlBackground(
                layout=layout,
                design=build_scene_design(
                    source_material=source_material,
                    information_pool=information_pool,
                    presentation_plan=presentation_plan,
                    html_direction=html_direction,
                    layout=layout,
                ),
            ),
        ),
        narration_text=text,
        narration_segments=segments,
        tts_config=TtsConfig(voice=str(spec.get("voice") or "zh-CN-XiaoxiaoNeural"), pitch="default"),
        scene_duration_seconds=duration,
        mg_overlays=[
            MgOverlay(
                overlay_id=new_overlay_id(),
                type="lower-third",
                segment_id=segments[0].segment_id if segments else None,
                content=MgOverlayContent(title=overlay_title[:28], body=overlay_body[:46]),
                duration_seconds=min(3.6, max(2.4, duration * 0.45)),
            )
        ],
    )


def build_scene_design(
    source_material: str,
    information_pool: list[str],
    presentation_plan: list[str],
    html_direction: str,
    layout: str,
) -> dict:
    brief_parts = [
        f"原始素材（优先保留事实和数据，不要压缩成 UI 指令）：\n{source_material}" if source_material else "",
        "信息池：\n" + "\n".join(f"- {item}" for item in information_pool) if information_pool else "",
        "口播 beat / 信息推进：\n" + "\n".join(f"- {item}" for item in presentation_plan) if presentation_plan else "",
        f"html-ppt 页面类型建议：{layout}",
        f"设计意图：{html_direction}" if html_direction else "",
        "\n".join(
            [
                "交给 html-ppt skill 发挥：",
                "- 从主题 token、页面类型和动画类出发，选择更像演示稿章节的版式。",
                "- 不要按字面做普通 bullet 胶囊列表；如果是要点内容，请转译成证据卡矩阵、领域地图、时间线、对比板、流程机器或环形系统。",
                "- 禁止 emoji 图标；需要图标感时使用 CSS/SVG 线框、编号、短标签、节点和连接线。",
                "- 最终定格必须保留所有关键视觉元素，并留出底部字幕安全区。",
            ]
        ),
    ]
    return {
        "ai_extra_prompt": "\n\n".join(part for part in brief_parts if part),
        "ai_script_html_direction": html_direction,
        "scene_ai_source_content": source_material,
        "scene_ai_information_pool": information_pool,
        "scene_ai_presentation_plan": presentation_plan,
    }


def build_segments(text: str) -> list[NarrationSegment]:
    sentences = [item.strip() for item in re.split(r"(?<=[。！？!?；;，,])", text) if item.strip()]
    if len(sentences) <= 1:
        return [NarrationSegment(segment_id="seg_1", headline="口播", voiceover_text=text)]
    midpoint = max(1, len(sentences) // 2)
    groups = ["".join(sentences[:midpoint]).strip(), "".join(sentences[midpoint:]).strip()]
    return [
        NarrationSegment(segment_id=f"seg_{idx}", headline=f"段落 {idx}", voiceover_text=part)
        for idx, part in enumerate(groups, start=1)
        if part
    ]


def build_segments_from_spec(raw_segments: object, fallback_text: str) -> list[NarrationSegment]:
    if not isinstance(raw_segments, list):
        return build_segments(fallback_text)
    segments: list[NarrationSegment] = []
    for idx, item in enumerate(raw_segments[:4], start=1):
        if isinstance(item, dict):
            text = str(item.get("voiceover_text") or item.get("text") or "").strip()
            headline = str(item.get("headline") or f"段落 {idx}").strip()
        else:
            text = str(item).strip()
            headline = f"段落 {idx}"
        if text:
            segments.append(NarrationSegment(segment_id=f"seg_{idx}", headline=headline, voiceover_text=text))
    return segments or build_segments(fallback_text)


def make_title(index: int, text: str) -> str:
    compact = re.sub(r"[，。！？!?；;、\s]+", "", text)
    return f"分镜 {index:02d} · {compact[:12] or '口播'}"


def estimate_scene_duration(text: str) -> float:
    clean_len = len("".join(text.split()))
    return round(min(10.0, max(5.0, clean_len / 6.0)), 1)


def clamp_duration(raw: object, text: str) -> float:
    try:
        value = float(raw) if raw is not None else estimate_scene_duration(text)
    except (TypeError, ValueError):
        value = estimate_scene_duration(text)
    return round(min(10.0, max(5.0, value)), 1)
