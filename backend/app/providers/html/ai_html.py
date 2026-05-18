from __future__ import annotations

import re

import httpx

from app.core.plan_schema import GlobalSettings, Scene


HTML_PPT_THEMES = [
    "minimal-white",
    "editorial-serif",
    "soft-pastel",
    "sharp-mono",
    "tokyo-night",
    "blueprint",
    "xiaohongshu-white",
    "magazine-bold",
    "cyberpunk-neon",
    "y2k-chrome",
    "corporate-clean",
    "pitch-deck-vc",
]

HTML_PPT_LAYOUTS = [
    "web-chapter",
    "cover",
    "bullets",
    "timeline",
    "comparison",
    "three-column",
    "cta",
    "kpi-grid",
    "big-quote",
    "image-hero",
    "process",
]

HTML_PPT_ANIMATIONS = [
    "fade-up",
    "fade-left",
    "fade-right",
    "zoom-pop",
    "stagger-list",
    "none",
]


class AiHtmlGenerator:
    def __init__(self, api_key: str, api_base: str, default_model: str) -> None:
        self.api_key = api_key
        self.api_base = normalize_chat_base(api_base)
        self.default_model = default_model

    def is_available(self) -> bool:
        return bool(self.api_key)

    async def generate(
        self,
        scene: Scene,
        settings: GlobalSettings,
        theme: str,
        layout: str,
        animation: str,
        extra_prompt: str = "",
        model: str | None = None,
    ) -> str:
        if not self.api_key:
            raise RuntimeError("AI_HTML_API_KEY is missing")
        prompt = build_prompt(scene, settings, theme, layout, animation, extra_prompt)
        payload = {
            "model": model or self.default_model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.48,
        }
        async with httpx.AsyncClient(timeout=180) as client:
            res = await client.post(
                f"{self.api_base}/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
                json=payload,
            )
            res.raise_for_status()
        content = res.json()["choices"][0]["message"]["content"]
        html = extract_html(content)
        return html


SYSTEM_PROMPT = """You generate one single-scene HTML chapter for an AI video workbench.
Return only complete HTML. Do not wrap it in Markdown. Do not explain.
The HTML must be static, deterministic, and safe for iframe srcdoc preview.
Use html-ppt skill principles: start from a theme token system, choose a page layout pattern, compose with reusable presentation primitives, then apply tasteful step-based animations.
Use web-video-presentation principles: one scene is one chapter, with visual objects driven by narration beats.
Do not include presenter notes, network calls, forms, or external scripts.
The page must fit exactly in the requested resolution with no scrollbars."""


def build_prompt(scene: Scene, settings: GlobalSettings, theme: str, layout: str, animation: str, extra_prompt: str) -> str:
    segments = "\n".join(
        f"- start {float(s.start_seconds or 0):.2f}s: {s.headline or s.segment_id}: {s.voiceover_text}"
        for s in scene.narration_segments
    )
    overlays = "\n".join(
        f"- {o.type}: {o.content.title or ''} {o.content.body or ''}".strip()
        for o in scene.mg_overlays
        if o.enabled
    )
    return f"""
Generate a complete standalone HTML document for one video scene.

Canvas:
- width: {settings.resolution.width}px
- height: {settings.resolution.height}px
- aspect ratio: {settings.aspect_ratio}
- no scrolling, no overflow
- This is the final export frame size. Design for exactly {settings.resolution.width}x{settings.resolution.height}; the preview iframe is only a scaled-down view of that same canvas.
- The root visual scene must be a fixed-size canvas: width:{settings.resolution.width}px; height:{settings.resolution.height}px; transform-origin: top left is handled by the host, do not scale internally.
- Put all audience-facing content inside a safe area of at least 96px left/right and 72px top/bottom. Reserve at least 150px bottom safe space for host-rendered subtitles.
- Avoid layouts that depend on browser viewport size, body scroll, horizontal overflow, or content outside the 1920x1080 frame.

web-video choices:
- theme: {theme}
- layout: {layout}
- animation: {animation}
- project common CSS theme: {settings.theme}
- You must use the shared common.css variables for the project-wide visual identity. Do not override the palette away from this project theme; only compose with var(--surface), var(--surface-2), var(--surface-3), var(--text), var(--text-mute), var(--rule), var(--accent), var(--accent-soft), var(--accent-glow), var(--font-display-cn), var(--font-body), and var(--font-mono).

html-ppt skill mode:
- Think like a single-slide html-ppt author: pick a strong template pattern first, then fill it with this scene's material.
- Available page patterns: web-chapter, cover, bullets, timeline, comparison, three-column, cta, kpi-grid, big-quote, image-hero, process.
- Use the selected layout as a starting point, not a prison. If the content needs a richer composition, combine layout primitives while keeping the chosen layout's intent.
- Prefer presentation primitives over raw paragraphs: deck header/kicker, hero title, evidence cards, metric blocks, process lanes, timeline rails, comparison columns, quote blocks, SVG connectors, nodes, axis/grid, final takeaway panel.
- Use data-step-start on every revealable primitive. You may also add data-anim="{animation}" or anim-* classes, but the timing source must be data-step-start so the host can sync with narration.
- Speaker notes, presenter-only explanations, and full narration must not appear in the slide. Only audience-facing short labels and evidence should be visible.
- Every scene should feel like one polished presentation chapter from a coherent deck, not a standalone ad banner or generic AI-generated webpage.

Scene:
- title: {scene.scene_title}
- kicker: {scene.scene_kicker or ""}
- summary: {scene.scene_summary or ""}
- narration: {scene.narration_text}

Narration segments:
{segments}

MG overlay context already exists in the editor and may be rendered separately, but you may reserve visual space for it:
{overlays}

Mandatory chapter design constraints:
- Treat this scene as one web-video chapter, not a static PPT page.
- Split the scene into 3-5 narration beats. Each beat must have a visual object with data-step-start="seconds" and optional data-step-end="seconds".
- The page must contain at least one real visual system: timeline, flow pipeline, comparison machine, orbit diagram, grid of evidence cards, SVG connector map, or chart-like metric board.
- Do not render subtitles or full narration captions inside the HTML. The host video player renders subtitles separately; only reserve safe space if needed.
- At the final frame, all important visual objects must remain visible together. Use .is-active states so a host runtime can reveal every data-step-start element when the scene completes.
- Do not return a mostly blank hero page. There must be at least 6 visible content elements excluding subtitles/MG overlays.
- Use shared project CSS tokens and primitives: var(--surface), var(--surface-2), var(--text), var(--text-mute), var(--accent), var(--font-display-cn), var(--font-mono), .scene, .content, .card, .hero-num, .rule.
- You may include an inline <style>, but colors and fonts must use CSS variables; no purple/blue/pink AI gradients, no emoji icons, no fake logos, no fake data.
- Use CSS transitions keyed by .is-active; do not use setTimeout, setInterval, random animation, or page-load sequencing for narrative beats.
- Visual animation must be content-driven: nodes light up, lines draw, cards get crossed/activated, bars grow, evidence moves into place.
- Keep all content inside the {settings.resolution.width}x{settings.resolution.height} safe area. Use large readable typography for this exact video resolution.
- Include only audience-facing concise text.
- Return only HTML.

How to interpret the extra direction:
- Treat extra direction as source material and visual intent, not permission to violate the quality gate below.
- If the extra direction contains "信息池", "开发计划", "step", or bullet-like instructions, use them to decide content hierarchy and timing. Do not paste them as a plain checklist.
- If the user asks for icons, bullets, or list rows, translate that into a designed visual system: domain map, orbit diagram, policy lever board, matrix of evidence cards, flow machine, or connected chapter board.
- If the user asks for a centered title plus bullets, improve it into an editorial chapter composition with a strong title block, large visual system, and clear end-state frame.
- If the extra direction contains raw source material, preserve its facts and data, but rewrite the visible text into concise slide labels. The raw material is for design reasoning, not for long paragraphs on screen.

Quality gate before returning:
- Do not make the main visual a generic vertical list of rounded pills, icon+sentence rows, or a centered small title over pale cards.
- Do not use emoji icons. Use CSS/SVG primitives, line icons, labels, rings, axes, connectors, nodes, cards, and chart shapes.
- Do not use low-contrast white text on cream/pastel surfaces. Main title and core labels must be readable at 1920x1080 export resolution.
- Do not drift into blue/pink/purple SaaS gradients unless the project common CSS theme explicitly supports it. For paper/editorial themes, use paper texture, red/accent typography, ink-like rules, and e-ink/magazine spacing.
- If the selected layout is "bullets", bullets are only a content organization hint. The final page still needs a visual system, not a text list.
- Make the final frame look like a designed presentation chapter: at least one large visual structure, 6+ visible content elements, and all key elements visible together after the last step.

Extra user direction:
{extra_prompt}
"""


def extract_html(content: str) -> str:
    match = re.search(r"```(?:html)?\s*(.*?)```", content, flags=re.S | re.I)
    if match:
        content = match.group(1)
    content = content.strip()
    if "<html" not in content.lower():
        content = f"<!doctype html><html lang=\"zh-CN\"><head><meta charset=\"utf-8\"></head><body>{content}</body></html>"
    return content


def normalize_chat_base(api_base: str) -> str:
    base = api_base.rstrip("/")
    suffix = "/chat/completions"
    if base.endswith(suffix):
        base = base[: -len(suffix)]
    return base.rstrip("/")
