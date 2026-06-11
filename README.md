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

## Desktop packaging

This branch includes an Electron shell for local desktop distribution. The desktop app starts a local FastAPI backend, serves the built frontend from that backend, and stores runtime data under the user's app-data directory instead of this source tree.

```bash
cd ai-video-studio
ELECTRON_MIRROR=https://npmmirror.com/mirrors/electron/ npm install
cd backend && python3 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt
cd ..
npm run desktop:dist:mac
```

The macOS artifact is written to `release/`. The Windows target is configured as `npm run desktop:dist:win`, but it should be built on Windows or a CI runner with the required Windows packaging toolchain.

Desktop runtime notes:

- AI keys are saved to the desktop app's user-data `.env`, not committed source files.
- Projects are saved under the desktop app's user-data `studio-projects` directory.
- Export still needs FFmpeg and a usable HyperFrames command on the user's machine unless those are bundled separately.
- Edge TTS still needs the configured TTS runtime path unless we later bundle that Node script and its dependencies.

## Notes

Runtime project data is stored under `studio-projects/<project_id>/` and ignored by git. The MVP starts from blank projects only, matching the implementation plan.

Set `AI_HTML_API_KEY`, `AI_HTML_API_BASE`, and `AI_HTML_MODEL` to enable both AI script splitting and html-ppt style scene HTML generation.

## License

AI Video Studio Community Edition is governed by the standard GNU Affero
General Public License v3.0 (`AGPL-3.0`).

Commercial use is permitted, subject to full compliance with AGPL-3.0.

If you require a commercial license that provides an exemption from
AGPL-3.0 obligations, see `COMMERCIAL-LICENSE.md` and contact the
repository owner through the repository profile or issue template.
