from fastapi import APIRouter
from pydantic import BaseModel
from config import get_all_user_settings, update_user_settings

router = APIRouter()


class UpdateSettingsRequest(BaseModel):
    ai_provider: str | None = None
    openai_api_key: str | None = None
    openai_model: str | None = None
    gemini_api_key: str | None = None
    gemini_model: str | None = None
    ollama_base_url: str | None = None
    ollama_model: str | None = None


@router.get("/")
def get_settings():
    """Get current settings (API keys are masked)."""
    return get_all_user_settings()


@router.post("/")
def save_settings(req: UpdateSettingsRequest):
    """Update settings. Only provided fields are updated."""
    return update_user_settings(req.model_dump(exclude_none=True))


@router.post("/test")
async def test_provider(req: UpdateSettingsRequest):
    """Test if a provider connection works with given settings."""
    from ai.openai_provider import OpenAIProvider
    from ai.gemini_provider import GeminiProvider
    from ai.ollama_provider import OllamaProvider

    provider_name = req.ai_provider
    if not provider_name:
        return {"success": False, "message": "Provider seçilmedi"}

    if provider_name == "openai":
        p = OpenAIProvider()
        if req.openai_api_key:
            p.api_key = req.openai_api_key
        ok = await p.is_available()
        return {"success": ok, "message": "OpenAI bağlantısı başarılı!" if ok else "OpenAI API key geçersiz veya bağlantı kurulamadı"}

    elif provider_name == "gemini":
        p = GeminiProvider()
        if req.gemini_api_key:
            p.api_key = req.gemini_api_key
        ok = await p.is_available()
        return {"success": ok, "message": "Gemini bağlantısı başarılı!" if ok else "Gemini API key geçersiz veya bağlantı kurulamadı"}

    elif provider_name == "ollama":
        p = OllamaProvider()
        if req.ollama_base_url:
            p.base_url = req.ollama_base_url
        ok = await p.is_available()
        return {"success": ok, "message": "Ollama bağlantısı başarılı!" if ok else "Ollama sunucusuna bağlanılamadı. 'ollama serve' çalışıyor mu?"}

    return {"success": False, "message": "Bilinmeyen provider"}
