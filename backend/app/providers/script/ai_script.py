from __future__ import annotations

import json
import re
from typing import Any

import httpx


SYSTEM_PROMPT = """你是 AI 视频工作台的分镜编导。
任务：把用户提供的长口播稿拆成适合短视频制作的分镜工程。
只返回严格 JSON，不要 Markdown，不要解释。
每个分镜应对应 5-10 秒口播，文案要自然可读，不要丢失原文核心观点。
每个分镜要同时给出原始素材摘录、信息池、口播节奏、HTML-PPT 页面类型建议和半透明 MG 标题卡建议。
参考 web-design-website 演示稿模式：一个分镜像一个 chapter，底部有栏目导航，内部按 step 逐次显示视觉元素。
重要：拆分阶段不要替 HTML 设计师写死具体 UI。保持原始素材和语义结构，让后续 html-ppt skill 根据主题、布局和动画来发挥。"""

SCENE_DRAFT_SYSTEM_PROMPT = """你是 AI 视频工作台的单分镜编导。
任务：根据用户提供的“分镜内容”和可选“口播文案”，整理成一个可审核、可回填到当前分镜的制作方案。
只返回严格 JSON，不要 Markdown，不要解释。
如果用户提供了口播文案，narration_text 必须严格使用用户文案，不要改写、增删事实或重排表达。
如果用户没有提供口播文案，则根据分镜内容写一段自然口播。
方案要包含原始素材摘录、信息池、口播节奏、HTML-PPT 页面类型建议和半透明 MG 标题卡建议。
参考 web-design-website 演示稿模式：一个分镜像一个 chapter，内部按 step 逐次显示视觉元素，最后定格保留全部关键元素。
重要：单镜整理阶段也不要写死具体 UI。请保留原始素材、事实和节奏，只给 html-ppt 可发挥的设计意图。"""


class AiScriptSplitter:
    def __init__(self, api_key: str, api_base: str, default_model: str) -> None:
        self.api_key = api_key
        self.api_base = normalize_chat_base(api_base)
        self.default_model = default_model

    def is_available(self) -> bool:
        return bool(self.api_key)

    async def split(self, script: str, direction: str = "", model: str | None = None) -> list[dict[str, Any]]:
        if not self.api_key:
            raise RuntimeError("AI script provider is missing API key")
        payload = {
            "model": model or self.default_model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": build_prompt(script, direction)},
            ],
            "temperature": 0.45,
        }
        async with httpx.AsyncClient(timeout=180) as client:
            res = await client.post(
                f"{self.api_base}/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
                json=payload,
            )
            res.raise_for_status()
        content = res.json()["choices"][0]["message"]["content"]
        data = extract_json(content)
        scenes = data if isinstance(data, list) else data.get("scenes", [])
        if not isinstance(scenes, list) or not scenes:
            raise ValueError("AI did not return scenes")
        return [item for item in scenes if isinstance(item, dict)]

    async def draft_scene(
        self,
        scene_content: str,
        narration_text: str = "",
        direction: str = "",
        model: str | None = None,
    ) -> dict[str, Any]:
        if not self.api_key:
            raise RuntimeError("AI script provider is missing API key")
        payload = {
            "model": model or self.default_model,
            "messages": [
                {"role": "system", "content": SCENE_DRAFT_SYSTEM_PROMPT},
                {"role": "user", "content": build_scene_draft_prompt(scene_content, narration_text, direction)},
            ],
            "temperature": 0.42,
        }
        async with httpx.AsyncClient(timeout=180) as client:
            res = await client.post(
                f"{self.api_base}/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
                json=payload,
            )
            res.raise_for_status()
        content = res.json()["choices"][0]["message"]["content"]
        data = extract_json(content)
        if isinstance(data, dict) and isinstance(data.get("scene"), dict):
            data = data["scene"]
        if not isinstance(data, dict) or not data:
            raise ValueError("AI did not return a scene draft")
        return data


def build_prompt(script: str, direction: str) -> str:
    return f"""
请将下面的口播稿拆分成视频分镜。返回 JSON：
{{
  "scenes": [
    {{
      "title": "分镜标题，短而有信息量",
      "kicker": "可选栏目/章节",
      "summary": "这一镜讲什么",
      "source_material": "从原文中摘出的这一镜原始素材/事实段落，尽量保留原句和数据",
      "narration_text": "这一镜完整口播，5-10 秒",
      "target_duration_seconds": 7,
      "segments": [
        {{"headline": "段落标题", "voiceover_text": "分段口播文本"}}
      ],
      "information_pool": [
        "这一镜依赖的事实、素材、文章观点或数据来源说明"
      ],
      "presentation_plan": [
        "beat 1 (~3s)：这一句口播表达什么信息，适合出现哪类证据/概念",
        "beat 2 (~4s)：这一句推进什么观点，适合强化哪类数据关系",
        "beat 3 (~3s)：最后要让观众记住什么结论"
      ],
      "html_layout": "web-chapter|cover|bullets|timeline|comparison|three-column|cta",
      "html_direction": "给 html-ppt skill 的设计意图：该用哪类页面模式、信息关系是什么、哪些内容需要被强调；不要写具体像素、图标或普通列表",
      "mg_title": "半透明 MG 标题卡标题",
      "mg_body": "半透明 MG 标题卡小结"
    }}
  ]
}}

硬性要求：
- 口播稿必须尽量完整覆盖，不要编造事实。
- 每个分镜 5-10 秒，中文通常控制在 30-65 字。
- source_material 必须保留该镜对应的原始素材/事实来源，优先使用原文句子，不要改写成 UI 指令。
- narration_text 要可以直接拿去配音。
- segments 最多 3 段，用于字幕/小节对齐。
- information_pool 要像“信息池”：列出该镜使用了原文哪些事实、数据、素材或观点。
- presentation_plan 只写口播 beat 与信息推进，不要写“某元素从右滑入、标题居中、圆形图标列表”等施工细节。
- html_layout 是给 html-ppt skill 的页面类型建议：web-chapter 章节叙事、timeline 时间/演进、comparison 对比、three-column 三组并列、bullets 要点卡片、cover 开场、cta 收束。
- html_direction 只写设计意图和信息关系，例如“用时间线表达版本演进”“用对比板表达前后变化”“用证据卡矩阵表达三组事实”。不要写具体像素、图标清单、emoji、颜色堆叠或普通 bullet UI。
- mg_title/mg_body 要像穿插进来的标题、小结，不要过长。

用户额外方向：
{direction or "无"}

口播稿：
{script.strip()}
"""


def build_scene_draft_prompt(scene_content: str, narration_text: str, direction: str) -> str:
    narration_rule = (
        "用户提供了口播文案：narration_text 必须逐字使用这段口播；segments 只能按这段口播切分，不得改写。"
        if narration_text.strip()
        else "用户没有提供口播文案：请根据分镜内容写一段自然、适合配音的口播。"
    )
    return f"""
请把下面的单个分镜内容整理成可回填到 AI 视频工作台的分镜方案。返回 JSON：
{{
  "title": "当前分镜标题，短而有信息量",
  "kicker": "可选栏目/章节标签，例如 趋势二 / 问题一 / 结论",
  "summary": "这一镜讲什么",
  "source_material": "用户分镜内容中支撑这一镜的原始素材/事实段落，尽量保留原句和数据",
  "narration_text": "完整口播文案",
  "target_duration_seconds": 9,
  "segments": [
    {{"headline": "小节标题", "voiceover_text": "该小节口播文本"}}
  ],
  "information_pool": [
    "该镜用到的事实、数据、观点、素材依据"
  ],
  "presentation_plan": [
    "beat 1 (~3s)：这一句口播表达什么信息，适合出现哪类证据/概念",
    "beat 2 (~4s)：这一句推进什么观点，适合强化哪类数据关系",
    "beat 3 (~3s)：最后要让观众记住什么结论"
  ],
  "html_layout": "web-chapter|cover|bullets|timeline|comparison|three-column|cta",
  "html_direction": "给 html-ppt skill 的设计意图：页面类型、信息关系、强调重点；不要写具体像素、图标或普通列表",
  "mg_title": "半透明 MG 标题卡标题",
  "mg_body": "半透明 MG 标题卡小结"
}}

硬性要求：
- {narration_rule}
- 如果分镜内容包含多组数据、增长、占比，优先推荐 bullets / comparison / three-column；如果是演进过程，优先 timeline；如果是章节叙事，优先 web-chapter。
- source_material 必须保留用户分镜内容里的原始事实、数据和原句，不要压缩成 UI 指令。
- narration_text 应适合直接生成配音；未提供口播时通常控制在 40-90 字，视分镜内容复杂度可到 20 秒以内。
- segments 最多 4 段，用于字幕、MG 和逐步呈现。
- information_pool 像资料池，不要写空泛词。
- presentation_plan 写口播 beat 与信息推进，不要写具体 UI 动作、像素、图标清单或颜色。
- html_direction 只给 html-ppt 的设计意图和信息关系，例如“领域扩散”“政策杠杆”“时间演进”“前后对比”“证据矩阵”。不要指定普通 bullet 列表、emoji 图标、圆形图标行、小标题居中浅卡片等低级实现。
- 不要编造分镜内容没有支持的事实；可以把用户提供的分镜内容重组为更清晰的视觉表达。

用户额外要求：
{direction or "无"}

用户口播文案（可能为空）：
{narration_text.strip() or "无"}

分镜内容（必填）：
{scene_content.strip()}
"""


def extract_json(content: str) -> Any:
    match = re.search(r"```(?:json)?\s*(.*?)```", content, flags=re.S | re.I)
    if match:
        content = match.group(1)
    return json.loads(content.strip())


def normalize_chat_base(api_base: str) -> str:
    base = api_base.rstrip("/")
    suffix = "/chat/completions"
    if base.endswith(suffix):
        base = base[: -len(suffix)]
    return base.rstrip("/")
