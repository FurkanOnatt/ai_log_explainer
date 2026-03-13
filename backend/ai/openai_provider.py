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
RETRY_DELAYS = [5, 15, 30]


class OpenAIProvider(BaseAIProvider):
    name = "openai"

    def __init__(self):
        self.api_key = None
        self.model = None

    def _load(self):
        self.api_key = settings.OPENAI_API_KEY
        self.model = settings.OPENAI_MODEL

    async def is_available(self) -> bool:
        self._load()
        return bool(self.api_key and self.api_key != "your-openai-api-key-here")

    async def explain(self, level: str, message: str, source: str = "", context: str = "") -> AIExplanationResult:
        self._load()
        from openai import AsyncOpenAI

        client = AsyncOpenAI(api_key=self.api_key)
        user_prompt = build_user_prompt(level, message, source, context)

        last_error = None

        for attempt in range(MAX_RETRIES):
            try:
                response = await client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": user_prompt},
                    ],
                    temperature=0.3,
                    max_tokens=1000,
                )

                text = response.choices[0].message.content or ""
                return parse_ai_response(text, self.name)

            except Exception as e:
                last_error = e
                error_str = str(e)

                if "429" in error_str or "rate" in error_str.lower() or "quota" in error_str.lower():
                    if attempt < MAX_RETRIES - 1:
                        wait = RETRY_DELAYS[attempt]
                        await asyncio.sleep(wait)
                        continue

                    return AIExplanationResult(
                        what_happened="OpenAI API kota/rate limiti aşıldı (429).",
                        why_happened=(
                            "Dakikalık istek veya token limiti aşıldı.\n"
                            "- Free tier kullanıyorsanız limitler oldukça düşüktür\n"
                            "- Çok fazla istek kısa sürede gönderilmiş olabilir"
                        ),
                        what_to_do=(
                            "1. Birkaç dakika bekleyip tekrar deneyin\n"
                            "2. https://platform.openai.com/usage adresinden kotanızı kontrol edin\n"
                            "3. Daha ucuz model deneyin (gpt-4o-mini)\n"
                            "4. Alternatif: Gemini veya Ollama provider'a geçin"
                        ),
                        provider=self.name,
                    )

                break

        error_msg = str(last_error) if last_error else "Bilinmeyen hata"

        if "auth" in error_msg.lower() or "invalid" in error_msg.lower() or "incorrect" in error_msg.lower():
            return AIExplanationResult(
                what_happened="OpenAI API key geçersiz.",
                why_happened="Girdiğiniz API anahtarı OpenAI tarafından reddedildi.",
                what_to_do=(
                    "1. https://platform.openai.com/api-keys adresinden yeni key oluşturun\n"
                    "2. Ayarlar panelinden yeni key'i yapıştırın\n"
                    "3. Key'in 'sk-' ile başladığından emin olun"
                ),
                provider=self.name,
            )

        if "model" in error_msg.lower() and "not found" in error_msg.lower():
            return AIExplanationResult(
                what_happened=f"Model bulunamadı: {self.model}",
                why_happened="Seçilen model hesabınızda kullanılamıyor olabilir.",
                what_to_do=(
                    "1. Ayarlar'dan farklı model seçin (gpt-4o-mini önerilir)\n"
                    "2. Free tier hesaplarda bazı modeller kullanılamaz"
                ),
                provider=self.name,
            )

        return AIExplanationResult(
            what_happened=f"OpenAI API hatası: {error_msg[:200]}",
            why_happened="API çağrısı sırasında beklenmeyen bir hata oluştu.",
            what_to_do=(
                "1. İnternet bağlantınızı kontrol edin\n"
                "2. API key'inizin geçerli olduğundan emin olun\n"
                "3. Birkaç dakika sonra tekrar deneyin"
            ),
            provider=self.name,
        )
