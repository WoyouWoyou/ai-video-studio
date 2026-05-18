from __future__ import annotations

import base64
from pathlib import Path

import httpx

from app.providers.image.base import GenerationResult, ImageProvider


class GeminiBananaProvider(ImageProvider):
    name = "gemini-banana"
    requires_env = ["GEMINI_API_KEY"]

    def __init__(self, api_key: str, model: str) -> None:
        self.api_key = api_key
        self.model = model

    def is_available(self) -> bool:
        return bool(self.api_key)

    async def generate(
        self,
        prompt: str,
        output_path: Path,
        aspect_ratio: str,
        resolution: str,
        reference_images: list[Path] | None = None,
        seed: int | None = None,
        model: str | None = None,
    ) -> GenerationResult:
        if not self.api_key:
            raise RuntimeError("GEMINI_API_KEY is missing")
        selected_model = model or self.model
        parts: list[dict] = [{"text": f"{prompt}\nAspect ratio: {aspect_ratio}. Resolution: {resolution}."}]
        for image in reference_images or []:
            parts.append(
                {
                    "inlineData": {
                        "mimeType": "image/png",
                        "data": base64.b64encode(image.read_bytes()).decode("ascii"),
                    }
                }
            )
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{selected_model}:generateContent"
        async with httpx.AsyncClient(timeout=120) as client:
            res = await client.post(url, params={"key": self.api_key}, json={"contents": [{"parts": parts}]})
            res.raise_for_status()
        data = res.json()
        for part in data.get("candidates", [{}])[0].get("content", {}).get("parts", []):
            inline = part.get("inlineData") or part.get("inline_data")
            if inline and inline.get("data"):
                output_path.parent.mkdir(parents=True, exist_ok=True)
                output_path.write_bytes(base64.b64decode(inline["data"]))
                return GenerationResult(output_path=output_path, model=selected_model, seed=seed)
        raise RuntimeError("Gemini response did not include image data")
