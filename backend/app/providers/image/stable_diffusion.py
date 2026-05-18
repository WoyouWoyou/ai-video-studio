from __future__ import annotations

import base64
from pathlib import Path

import httpx

from app.providers.image.base import GenerationResult, ImageProvider


class StableDiffusionProvider(ImageProvider):
    name = "stable-diffusion"
    requires_env = ["SD_API_BASE"]

    def __init__(self, api_base: str, sampler: str, steps: int) -> None:
        self.api_base = api_base.rstrip("/")
        self.sampler = sampler
        self.steps = steps

    def is_available(self) -> bool:
        return bool(self.api_base)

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
        width, height = (1080, 1920) if aspect_ratio == "9:16" else (1920, 1080)
        payload = {
            "prompt": prompt,
            "negative_prompt": "low quality, blurry, distorted text",
            "steps": self.steps,
            "sampler_name": self.sampler,
            "width": width,
            "height": height,
            "seed": seed if seed is not None else -1,
        }
        async with httpx.AsyncClient(timeout=180) as client:
            res = await client.post(f"{self.api_base}/sdapi/v1/txt2img", json=payload)
            res.raise_for_status()
        image_b64 = res.json()["images"][0]
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(base64.b64decode(image_b64.split(",", 1)[-1]))
        return GenerationResult(output_path=output_path, model=model or "auto1111-compatible", seed=seed)
