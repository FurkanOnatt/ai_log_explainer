import asyncio

from ai.base_provider import (
    BaseAIProvider,
    AIExplanationResult,
    SYSTEM_PROMPT,
    build_user_prompt,
    parse_ai_response,
)
from config import settings

MAX_RETRIES = 3
RETRY_DELAYS = [6, 15, 30]


class GeminiProvider(BaseAIProvider):
    name = "gemini"

    def __init__(self):
        self.api_key = None
        self.model = None

    def _load(self):
        self.api_key = settings.GEMINI_API_KEY
        self.model = settings.GEMINI_MODEL

    async def is_available(self) -> bool:
        self._load()
        return bool(self.api_key and self.api_key != "your-gemini-api-key-here")

    async def explain(self, level: str, message: str, source: str = "", context: str = "") -> AIExplanationResult:
        self._load()
        import google.generativeai as genai

        genai.configure(api_key=self.api_key)

        user_prompt = build_user_prompt(level, message, source, context)
        full_prompt = f"{SYSTEM_PROMPT}\n\n{user_prompt}"

        last_error = None

        for attempt in range(MAX_RETRIES):
            try:
                model = genai.GenerativeModel(self.model)

                response = model.generate_content(
                    full_prompt,
                    generation_config=genai.GenerationConfig(
                        temperature=0.3,
                        max_output_tokens=1000,
                    ),
                )

                text = response.text or ""
                return parse_ai_response(text, self.name)

            except Exception as e:
                last_error = e
                error_str = str(e)

                # 429 Rate limit / quota exceeded -- retry with backoff
                if "429" in error_str or "quota" in error_str.lower() or "rate" in error_str.lower():
                    if attempt < MAX_RETRIES - 1:
                        wait = RETRY_DELAYS[attempt]
                        await asyncio.sleep(wait)
                        continue

                    # All retries exhausted for rate limit
                    return AIExplanationResult(
                        what_happened="Gemini API kota limiti aşıldı (429 Too Many Requests).",
                        why_happened=(
                            "Gemini Free Tier günlük/dakikalık istek kotanız dolmuş.\n"
                            "Olası nedenler:\n"
                            "- Ücretsiz planda günlük istek sınırına ulaştınız\n"
                            "- Dakikalık istek limiti aşıldı\n"
                            "- Free tier kotanız sıfırlanmamış (genelde 24 saat sonra sıfırlanır)"
                        ),
                        what_to_do=(
                            "1. Birkaç dakika bekleyip tekrar deneyin\n"
                            "2. Kota sıfırlanması için 24 saat bekleyin\n"
                            "3. Google AI Studio'dan kotanızı kontrol edin: https://ai.dev/rate-limit\n"
                            "4. Farklı model deneyin (Ayarlar > gemini-1.5-flash)\n"
                            "5. Alternatif: OpenAI veya Ollama (ücretsiz, lokal) provider'a geçin"
                        ),
                        provider=self.name,
                    )

                # Other errors -- don't retry
                break

        # Non-retryable error
        error_msg = str(last_error) if last_error else "Bilinmeyen hata"

        if "api_key" in error_msg.lower() or "invalid" in error_msg.lower():
            return AIExplanationResult(
                what_happened=f"Gemini API key geçersiz.",
                why_happened="Girdiğiniz API anahtarı Google tarafından reddedildi.",
                what_to_do=(
                    "1. https://aistudio.google.com/apikey adresinden yeni key oluşturun\n"
                    "2. Ayarlar panelinden yeni key'i yapıştırın\n"
                    "3. Key'in başında/sonunda boşluk olmadığından emin olun"
                ),
                provider=self.name,
            )

        return AIExplanationResult(
            what_happened=f"Gemini API hatası: {error_msg[:200]}",
            why_happened="API çağrısı sırasında beklenmeyen bir hata oluştu.",
            what_to_do=(
                "1. İnternet bağlantınızı kontrol edin\n"
                "2. API key'inizin geçerli olduğundan emin olun\n"
                "3. Farklı bir model veya provider deneyin\n"
                "4. Birkaç dakika sonra tekrar deneyin"
            ),
            provider=self.name,
        )
