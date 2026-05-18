from __future__ import annotations

import re

from app.core.plan_schema import GlobalSettings


def common_css(settings: GlobalSettings) -> str:
    tokens = style_tokens(settings.theme)
    return f"""
:root {{
  --studio-width: {settings.resolution.width}px;
  --studio-height: {settings.resolution.height}px;
  --shell: {tokens['shell']};
  --surface: {tokens['surface']};
  --surface-2: {tokens['surface_2']};
  --surface-3: {tokens['surface_3']};
  --text: {tokens['text']};
  --text-2: {tokens['text_2']};
  --text-mute: {tokens['text_mute']};
  --text-faint: {tokens['text_faint']};
  --rule: {tokens['rule']};
  --accent: {tokens['accent']};
  --accent-soft: {tokens['accent_soft']};
  --accent-glow: {tokens['accent_glow']};
  --font-display-cn: {tokens['font_display_cn']};
  --font-display-en: {tokens['font_display_en']};
  --font-body: {tokens['font_body']};
  --font-mono: "JetBrains Mono", "SF Mono", ui-monospace, monospace;
  --paper: var(--surface-2);
  --paper-deep: var(--surface);
  --ink: var(--text);
  --ink-soft: var(--text-2);
  --ember: var(--accent);
  --bg: var(--surface);
  --bg-2: var(--surface-2);
  --fg: var(--text);
  --fg-soft: var(--text-2);
  --fg-mute: var(--text-mute);
  --fg-faint: var(--text-faint);
  --line: color-mix(in srgb, var(--rule) 38%, transparent);
  --line-mid: color-mix(in srgb, var(--rule) 58%, transparent);
  --line-strong: var(--rule);
  --f-serif: var(--font-display-cn);
  --f-sans: var(--font-body);
  --f-mono: var(--font-mono);
  --ease-enter: cubic-bezier(.2,.8,.2,1);
  --ease-exit: cubic-bezier(.4,0,1,1);
  --d-base: 480ms;
  --d-hero: 900ms;
}}
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; width: 100%; height: 100%; overflow: hidden; background: var(--surface); }}
body {{ font-family: var(--font-body); color: var(--text); }}
.scene {{ position: relative; width: 100vw; height: 100vh; overflow: hidden; color: var(--text); background:
  radial-gradient(circle at 18% 18%, rgba(255,255,255,.82), transparent 26%),
  linear-gradient(135deg, var(--surface-2) 0%, var(--surface) 48%, var(--surface-3) 100%); }}
.scene:before {{ content: ""; position: absolute; inset: 0; background-image: linear-gradient(rgba(20,17,11,.045) 1px, transparent 1px), linear-gradient(90deg, rgba(20,17,11,.03) 1px, transparent 1px); background-size: 42px 42px; opacity: .58; pointer-events: none; }}
.content {{ position: absolute; inset: 72px 96px; z-index: 2; display: grid; gap: 28px; }}
.kicker {{ letter-spacing: .18em; text-transform: uppercase; color: var(--accent); font-family: var(--font-mono); font-size: 18px; font-weight: 800; }}
h1, h2, h3 {{ margin: 0; font-family: var(--font-display-cn); color: var(--text); }}
h1 {{ font-size: clamp(64px, 7vw, 124px); line-height: .94; letter-spacing: -.055em; }}
h2 {{ font-size: clamp(44px, 5vw, 84px); line-height: 1; letter-spacing: -.04em; }}
p {{ margin: 0; font-size: 28px; line-height: 1.55; }}
.summary {{ max-width: 860px; color: color-mix(in srgb, var(--text) 72%, transparent); }}
.card-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; align-self: end; }}
.card {{ padding: 24px; background: rgba(255,255,255,.58); border: 1px solid color-mix(in srgb, var(--rule) 52%, transparent); box-shadow: 0 24px 80px rgba(59,45,28,.13); backdrop-filter: blur(14px); }}
.card h3 {{ margin: 0 0 8px; font-size: 26px; }}
.card p {{ font-size: 19px; line-height: 1.45; color: color-mix(in srgb, var(--text) 68%, transparent); }}
.hero-num {{ font-family: var(--font-display-en); font-style: italic; font-size: 164px; line-height: .82; letter-spacing: -.05em; color: var(--accent); }}
.rule {{ height: 1px; background: var(--rule); }}
.bg-image {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; filter: saturate(.96) contrast(.95); }}
.image-scrim {{ position: absolute; inset: 0; background: linear-gradient(90deg, rgba(0,0,0,.48), rgba(0,0,0,.12), rgba(0,0,0,.36)); z-index: 1; }}
.image-bg .content {{ color: white; text-shadow: 0 4px 22px rgba(0,0,0,.35); }}
.image-bg .summary, .image-bg h1, .image-bg h2 {{ color: rgba(255,255,255,.9); }}
.mg-overlay {{ position: absolute; z-index: 7; color: var(--text); background: var(--bg); opacity: 0; transform: translateY(24px); transition: opacity .36s ease, transform .36s ease, filter .36s ease; padding: var(--pad); border-radius: var(--radius); width: var(--width); min-height: var(--height); box-shadow: 0 26px 90px rgba(0,0,0,.22); border: 1px solid rgba(255,255,255,.2); }}
.mg-overlay.blur {{ backdrop-filter: blur(18px); }}
.mg-overlay h4 {{ margin: 0 0 8px; font-size: 28px; }}
.mg-overlay p {{ font-size: 20px; line-height: 1.45; opacity: .86; }}
.mg-overlay.is-active {{ opacity: 1; transform: translateY(0); filter: blur(0); }}
.chips {{ display: flex; gap: 8px; flex-wrap: wrap; margin-top: 14px; }}
.chip {{ padding: 6px 10px; border-radius: 999px; background: color-mix(in srgb, var(--accent) 72%, transparent); color: #111; font-size: 14px; font-weight: 800; }}
.subtitle-layer {{ position: absolute; left: 50%; transform: translateX(-50%); z-index: 9; width: min(86vw, 1280px); min-height: calc(var(--subtitle-size) * 2.4); text-align: center; pointer-events: none; }}
.subtitle-layer.bottom {{ bottom: var(--subtitle-offset); }}
.subtitle-layer.center {{ top: 50%; transform: translate(-50%, -50%); }}
.subtitle-layer.top {{ top: 8%; }}
.subtitle-line {{ position: absolute; left: 50%; top: 0; display: inline-block; width: max-content; max-width: 100%; opacity: 0; transform: translate(-50%, 10px); transition: opacity .24s ease, transform .24s ease; padding: 12px 22px; border-radius: 18px; color: var(--subtitle-color); background: var(--subtitle-bg); font-size: var(--subtitle-size); font-weight: 800; line-height: 1.35; text-shadow: 0 2px 6px rgba(0,0,0,.5); }}
.subtitle-line.is-active {{ opacity: 1; transform: translate(-50%, 0); }}
.step-fragment, [data-step-start] {{ opacity: 0; transform: translateY(26px); transition: opacity .42s ease, transform .42s ease, filter .42s ease; filter: blur(8px); }}
.step-fragment.is-active, [data-step-start].is-active {{ opacity: 1; transform: translateY(0); filter: blur(0); }}
.scene.is-complete .step-fragment, .scene.is-complete [data-step-start] {{ opacity: 1; transform: translateY(0); filter: blur(0); }}
.word-hot {{ color: var(--highlight-color); background: var(--highlight-bg); border-radius: 8px; padding: 0 4px; }}
.timeline .content {{ grid-template-columns: .8fr 1.2fr; align-items: center; }}
.comparison .card-grid {{ grid-template-columns: repeat(2, 1fr); }}
.three-column .card-grid {{ grid-template-columns: repeat(3, 1fr); }}
.cta .content {{ place-items: center; text-align: center; }}
.web-chapter .content.wv {{ inset: 64px 88px; grid-template-columns: minmax(0, .9fr) minmax(560px, 1.1fr); grid-template-rows: auto 1fr; align-items: stretch; }}
.wv__hero {{ align-self: start; max-width: 760px; }}
.wv__hero h1 {{ margin-top: 18px; font-size: clamp(68px, 6.4vw, 118px); }}
.wv__fallback {{ margin-top: 18px; display: inline-flex; border: 1px dashed var(--line-mid); padding: 8px 12px; font-family: var(--font-mono); font-size: 13px; color: var(--text-mute); }}
.wv__diagram {{ position: relative; grid-row: 1 / span 2; grid-column: 2; min-height: 760px; border: 1px solid var(--line); background: color-mix(in srgb, var(--surface-2) 72%, transparent); overflow: hidden; }}
.wv__diagram:before {{ content: ""; position: absolute; inset: 32px; border: 1px dashed var(--line-mid); }}
.wv__orbit {{ position: absolute; border: 1px solid var(--line-mid); border-radius: 50%; opacity: .55; }}
.wv__orbit--one {{ width: 520px; height: 520px; right: 92px; top: 88px; animation: wvDrift 7s ease-in-out infinite alternate; }}
.wv__orbit--two {{ width: 320px; height: 320px; right: 260px; bottom: 74px; animation: wvDrift 8.5s ease-in-out infinite alternate-reverse; }}
.wv__spine {{ position: absolute; left: 72px; right: 72px; top: 50%; display: grid; grid-template-columns: repeat(3, 1fr); gap: 24px; transform: translateY(-50%); }}
.wv__node {{ position: relative; min-height: 190px; border: 1px solid var(--line-mid); background: rgba(255,255,255,.44); padding: 22px; opacity: .42; filter: grayscale(.6); transition: opacity .5s var(--ease-enter), transform .5s var(--ease-enter), filter .5s var(--ease-enter), background .5s var(--ease-enter); }}
.wv__node:after {{ content: ""; position: absolute; left: 24px; right: 24px; bottom: 24px; height: 3px; background: var(--accent); transform: scaleX(0); transform-origin: left; transition: transform .7s var(--ease-enter); }}
.wv__node.is-active {{ opacity: 1; transform: translateY(-10px); filter: none; background: rgba(255,255,255,.72); box-shadow: 0 32px 90px rgba(40,30,15,.12); }}
.wv__node.is-active:after {{ transform: scaleX(1); }}
.wv__node span {{ display: block; font-family: var(--font-display-en); font-size: 72px; font-style: italic; color: var(--accent); line-height: .9; }}
.wv__node b {{ display: block; margin-top: 18px; font-size: 24px; line-height: 1.22; }}
.wv__side {{ align-self: end; max-width: 680px; border-top: 1px solid var(--line-mid); padding-top: 22px; }}
.wv__label {{ margin-bottom: 10px; font-family: var(--font-mono); font-size: 13px; letter-spacing: .22em; text-transform: uppercase; color: var(--accent); }}
.wv__side p {{ font-size: 24px; color: var(--text-mute); }}
.wv__beats {{ position: absolute; left: 88px; right: 88px; bottom: 54px; z-index: 4; display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px; pointer-events: none; }}
.wv__beat {{ padding: 20px 22px; min-height: 150px; background: rgba(20,17,11,.78); color: var(--surface-2); border: 1px solid rgba(255,255,255,.12); box-shadow: 0 22px 70px rgba(0,0,0,.22); }}
.wv__beat-index {{ font-family: var(--font-mono); font-size: 12px; letter-spacing: .18em; color: var(--accent); }}
.wv__beat h3 {{ margin-top: 10px; color: var(--surface-2); font-size: 24px; }}
.wv__beat p {{ margin-top: 8px; color: rgba(255,255,255,.72); font-size: 18px; line-height: 1.45; }}
@keyframes wvDrift {{ from {{ transform: translate(0,0) rotate(0deg); }} to {{ transform: translate(-28px,18px) rotate(8deg); }} }}
"""


def style_tokens(theme: str) -> dict[str, str]:
    presets = {
        "paper-red": {
            "shell": "#c8bca0",
            "surface": "#f1ebd8",
            "surface_2": "#f8f3e2",
            "surface_3": "#ebe3cc",
            "text": "#14110b",
            "text_2": "#2a261a",
            "text_mute": "#5e564a",
            "text_faint": "#8c8473",
            "rule": "#968e7a",
            "accent": "#c8260d",
            "accent_soft": "rgba(200, 38, 13, 0.10)",
            "accent_glow": "rgba(200, 38, 13, 0.30)",
            "font_display_cn": '"Noto Serif SC", "Source Han Serif SC", serif',
            "font_display_en": '"Playfair Display", "Times New Roman", serif',
            "font_body": '"Source Serif 4", "Noto Serif SC", serif',
        },
        "ink-gold": {
            "shell": "#1d1912",
            "surface": "#12100c",
            "surface_2": "#201b13",
            "surface_3": "#312617",
            "text": "#f4ead4",
            "text_2": "#dccaa7",
            "text_mute": "#a99773",
            "text_faint": "#74674e",
            "rule": "#77623b",
            "accent": "#f0c05a",
            "accent_soft": "rgba(240, 192, 90, 0.14)",
            "accent_glow": "rgba(240, 192, 90, 0.34)",
            "font_display_cn": '"Noto Serif SC", "Source Han Serif SC", serif',
            "font_display_en": '"Instrument Serif", "Times New Roman", serif',
            "font_body": '"Noto Serif SC", serif',
        },
        "blueprint": {
            "shell": "#0d243d",
            "surface": "#102b47",
            "surface_2": "#163b60",
            "surface_3": "#0a1c31",
            "text": "#eaf6ff",
            "text_2": "#c2dff4",
            "text_mute": "#88aeca",
            "text_faint": "#5f809a",
            "rule": "#67a7d8",
            "accent": "#58c7ff",
            "accent_soft": "rgba(88, 199, 255, 0.13)",
            "accent_glow": "rgba(88, 199, 255, 0.32)",
            "font_display_cn": '"Noto Sans SC", "Source Han Sans SC", sans-serif',
            "font_display_en": '"Space Grotesk", "Arial", sans-serif',
            "font_body": '"Noto Sans SC", sans-serif',
        },
        "clean-white": {
            "shell": "#d9dde2",
            "surface": "#edf0f2",
            "surface_2": "#ffffff",
            "surface_3": "#dfe4e8",
            "text": "#16191d",
            "text_2": "#2c333a",
            "text_mute": "#65717c",
            "text_faint": "#9aa4ad",
            "rule": "#b8c2cc",
            "accent": "#1f6feb",
            "accent_soft": "rgba(31, 111, 235, 0.10)",
            "accent_glow": "rgba(31, 111, 235, 0.28)",
            "font_display_cn": '"Noto Sans SC", "Source Han Sans SC", sans-serif',
            "font_display_en": '"Inter", "Arial", sans-serif',
            "font_body": '"Noto Sans SC", sans-serif',
        },
    }
    return presets.get(theme, presets["paper-red"])


def common_css_href(settings: GlobalSettings, export_mode: bool = False) -> str:
    return "../assets/html/common.css" if export_mode else f"/static/projects/{settings.project_id}/assets/html/common.css"


def inject_common_assets(html: str, settings: GlobalSettings, export_mode: bool = False, duration_seconds: float | None = None) -> str:
    href = common_css_href(settings, export_mode)
    link = f'<link rel="stylesheet" href="{href}" />'
    runtime = f"<script>{scene_time_runtime(duration_seconds)}</script>"
    if "studio:set-time" not in html:
        html = html.replace("</body>", f"{runtime}</body>") if "</body>" in html else f"{html}{runtime}"
    if "common.css" in html:
        if export_mode:
            return rewrite_common_css_href(html, href)
        return html
    if "</head>" in html:
        return html.replace("</head>", f"  {link}\n</head>")
    return f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8" />{link}</head><body>{html}</body></html>'


def rewrite_common_css_href(html: str, href: str) -> str:
    return re.sub(
        r'href=(["\'])(?:[^"\']*/)?common\.css\1',
        lambda match: f'href={match.group(1)}{href}{match.group(1)}',
        html,
        flags=re.I,
    )


def scene_time_runtime(duration_seconds: float | None = None) -> str:
    duration = max(float(duration_seconds or 99999), 1.2)
    return """
(function(){
  const sceneDuration = __SCENE_DURATION__;
  function bounds(el) {
    const start = Number(el.dataset.stepStart || el.dataset.start || 0);
    const rawEnd = el.dataset.stepEnd || el.dataset.end || '';
    const end = rawEnd === '' ? 99999 : Number(rawEnd);
    return { start, end };
  }
  function setSceneTime(t) {
    const complete = t >= sceneDuration - 0.05;
    document.querySelector('.scene')?.classList.toggle('is-complete', complete);
    const timed = Array.from(document.querySelectorAll('[data-step-start],[data-start],.step-fragment,.mg-overlay,.subtitle-line'));
    timed.forEach((el) => {
      const b = bounds(el);
      const isSubtitle = el.matches('.subtitle-line');
      const isVisual = el.matches('[data-step-start],.step-fragment') && !el.matches('.mg-overlay,.subtitle-line');
      if (isSubtitle) {
        el.classList.toggle('is-active', t >= b.start && t <= b.end);
        return;
      }
      el.classList.toggle('is-active', (complete && isVisual) || (t >= b.start && t <= b.end));
    });
  }
  window.__setStudioSceneTime = setSceneTime;
  window.addEventListener('message', (event) => {
    if (event.data && event.data.type === 'studio:set-time') setSceneTime(Number(event.data.time || 0));
  });
  setSceneTime(0);
})();
""".replace("__SCENE_DURATION__", f"{duration:.3f}")
