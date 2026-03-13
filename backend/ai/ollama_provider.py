from ai.base_provider import (
    BaseAIProvider,
    AIExplanationResult,
    SYSTEM_PROMPT,
    build_user_prompt,
    parse_ai_response,
)
from config import settings


class OllamaProvider(BaseAIProvider):
    name = "ollama"

    def __init__(self):
        self.base_url = None
        self.model = None

    def _load(self):
        self.base_url = settings.OLLAMA_BASE_URL
        self.model = settings.OLLAMA_MODEL

    async def is_available(self) -> bool:
        self._load()
        try:
            import httpx
            async with httpx.AsyncClient(timeout=5.0) as client:
                resp = await client.get(f"{self.base_url}/api/tags")
                return resp.status_code == 200
        except Exception:
            return False

    async def explain(self, level: str, message: str, source: str = "", context: str = "") -> AIExplanationResult:
        try:
            self._load()
            import httpx

            user_prompt = build_user_prompt(level, message, source, context)
            full_prompt = f"{SYSTEM_PROMPT}\n\n{user_prompt}"

            async with httpx.AsyncClient(timeout=120.0) as client:
                resp = await client.post(
                    f"{self.base_url}/api/generate",
                    json={
                        "model": self.model,
                        "prompt": full_prompt,
                        "stream": False,
                        "options": {
                            "temperature": 0.3,
                            "num_predict": 1000,
                        },
                    },
                )
                resp.raise_for_status()
                data = resp.json()
                text = data.get("response", "")

            return parse_ai_response(text, self.name)

        except Exception as e:
            return AIExplanationResult(
                what_happened=f"Ollama hatası: {str(e)}",
                why_happened="Ollama sunucusuna bağlanılamadı.",
                what_to_do="1. Ollama'nın çalıştığından emin olun (ollama serve)\n2. Model indirilmiş mi kontrol edin (ollama pull llama3)\n3. URL'yi kontrol edin: " + self.base_url,
                provider=self.name,
            )
