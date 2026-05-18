from app.providers.tts.edge_tts import EdgeTtsProvider


class TtsRegistry:
    def __init__(self, edge: EdgeTtsProvider) -> None:
        self.providers = {edge.name: edge}

    def get(self, name: str) -> EdgeTtsProvider:
        return self.providers[name]

    def statuses(self) -> list[dict]:
        return [
            {
                "kind": "tts",
                "name": name,
                "available": provider.is_available(),
                "requires_env": [],
                "voices": [
                    "zh-CN-XiaoxiaoNeural",
                    "zh-CN-YunyangNeural",
                    "zh-CN-XiaoyiNeural",
                    "zh-CN-YunjianNeural",
                    "zh-CN-YunxiNeural",
                    "zh-CN-YunxiaNeural",
                    "en-US-MichelleNeural",
                    "en-US-AriaNeural",
                    "en-US-GuyNeural",
                ],
            }
            for name, provider in self.providers.items()
        ]
