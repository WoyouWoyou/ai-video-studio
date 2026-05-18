from app.providers.image.bailian_wanx import BailianWanxProvider
from app.providers.image.gemini_banana import GeminiBananaProvider
from app.providers.image.stable_diffusion import StableDiffusionProvider


class ImageRegistry:
    def __init__(self, providers: list) -> None:
        self.providers = {provider.name: provider for provider in providers}

    def get(self, name: str):
        return self.providers[name]

    def statuses(self) -> list[dict]:
        return [
            {
                "kind": "image",
                "name": name,
                "available": provider.is_available(),
                "requires_env": provider.requires_env,
            }
            for name, provider in self.providers.items()
        ]

