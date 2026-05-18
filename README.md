# AI Video Studio

AI Video Studio is a local-first web workbench for turning segmented video plans into previewable, editable scenes. Each scene owns its background, narration, audio, subtitles, and translucent MG overlay tracks. Final export materializes a HyperFrames composition and renders the whole video in one pass.

## Stack

- Frontend: Vite, React, TypeScript, Tailwind, Radix UI, zustand, GSAP, zod
- Backend: FastAPI, Pydantic v2, httpx
- TTS: existing `../skills/edge-tts/scripts/tts-converter.js`
- Image providers: Gemini Nano Banana, DashScope Wanx, Stable Diffusion compatible API
- AI script split / AI HTML: OpenAI-compatible `/v1/chat/completions`
- Export: HyperFrames CLI

## Requirements

- Node.js >= 22
- FFmpeg in `PATH`
- Python 3.11+
- `npx hyperframes` available, or `../hyperframes_case/hyperframes` with Bun

## Start

```bash
cd ai-video-studio
cp .env.example .env
cd backend && python3 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt
cd ../frontend && npm install
cd ..
make check-deps
make dev
```

Open `http://localhost:5173`.

## Notes

Runtime project data is stored under `studio-projects/<project_id>/` and ignored by git. The MVP starts from blank projects only, matching the implementation plan.

Set `AI_HTML_API_KEY`, `AI_HTML_API_BASE`, and `AI_HTML_MODEL` to enable both AI script splitting and html-ppt style scene HTML generation.
