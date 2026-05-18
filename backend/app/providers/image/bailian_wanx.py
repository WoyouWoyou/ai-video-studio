from __future__ import annotations

import asyncio
from pathlib import Path

import httpx

from app.providers.image.base import GenerationResult, ImageProvider


class BailianWanxProvider(ImageProvider):
    name = "bailian-wanx"
    requires_env = ["DASHSCOPE_API_KEY"]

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
            raise RuntimeError("DASHSCOPE_API_KEY is missing")
        selected_model = model or self.model
        headers = {"Authorization": f"Bearer {self.api_key}", "X-DashScope-Async": "enable"}
        payload = {"model": selected_model, "input": {"prompt": prompt}, "parameters": {"size": _size_for_ratio(aspect_ratio), "seed": seed}}
        async with httpx.AsyncClient(timeout=120) as client:
            submit = await client.post(
                "https://dashscope.aliyuncs.com/api/v1/services/aigc/text2image/image-synthesis",
                headers=headers,
                json=payload,
            )
            submit.raise_for_status()
            task_id = submit.json()["output"]["task_id"]
            result_url = await self._poll(client, headers, task_id)
            image = await client.get(result_url)
            image.raise_for_status()
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(image.content)
        return GenerationResult(output_path=output_path, model=selected_model, seed=seed)

    async def _poll(self, client: httpx.AsyncClient, headers: dict, task_id: str) -> str:
        url = f"https://dashscope.aliyuncs.com/api/v1/tasks/{task_id}"
        for _ in range(60):
            res = await client.get(url, headers=headers)
            res.raise_for_status()
            data = res.json()
            status = data.get("output", {}).get("task_status")
            if status == "SUCCEEDED":
                return data["output"]["results"][0]["url"]
            if status in {"FAILED", "CANCELED", "UNKNOWN"}:
                raise RuntimeError(f"DashScope task failed: {data}")
            await asyncio.sleep(2)
        raise RuntimeError("DashScope task timed out")


def _size_for_ratio(aspect_ratio: str) -> str:
    return "1024*1792" if aspect_ratio == "9:16" else "1792*1024"
