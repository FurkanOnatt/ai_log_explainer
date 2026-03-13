import os
import json
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

SETTINGS_FILE = Path(__file__).parent / "user_settings.json"


def _load_user_settings() -> dict:
    """Load user settings from JSON file."""
    if SETTINGS_FILE.exists():
        try:
            return json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return {}
    return {}


def _save_user_settings(data: dict):
    """Save user settings to JSON file."""
    SETTINGS_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


class Settings:
    """Settings that can be overridden at runtime via the UI."""

    # App (static)
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "uploads")
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./log_analyzer.db")

    @property
    def AI_PROVIDER(self) -> str:
        return _load_user_settings().get("ai_provider") or os.getenv("AI_PROVIDER", "openai")

    @property
    def OPENAI_API_KEY(self) -> str:
        return _load_user_settings().get("openai_api_key") or os.getenv("OPENAI_API_KEY", "")

    @property
    def OPENAI_MODEL(self) -> str:
        return _load_user_settings().get("openai_model") or os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    @property
    def GEMINI_API_KEY(self) -> str:
        return _load_user_settings().get("gemini_api_key") or os.getenv("GEMINI_API_KEY", "")

    @property
    def GEMINI_MODEL(self) -> str:
        return _load_user_settings().get("gemini_model") or os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

    @property
    def OLLAMA_BASE_URL(self) -> str:
        return _load_user_settings().get("ollama_base_url") or os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

    @property
    def OLLAMA_MODEL(self) -> str:
        return _load_user_settings().get("ollama_model") or os.getenv("OLLAMA_MODEL", "llama3")


settings = Settings()


def get_all_user_settings() -> dict:
    """Return current settings (safe, no raw keys shown in full)."""
    data = _load_user_settings()
    return {
        "ai_provider": settings.AI_PROVIDER,
        "openai_api_key": _mask_key(settings.OPENAI_API_KEY),
        "openai_api_key_set": bool(settings.OPENAI_API_KEY and settings.OPENAI_API_KEY != "your-openai-api-key-here"),
        "openai_model": settings.OPENAI_MODEL,
        "gemini_api_key": _mask_key(settings.GEMINI_API_KEY),
        "gemini_api_key_set": bool(settings.GEMINI_API_KEY and settings.GEMINI_API_KEY != "your-gemini-api-key-here"),
        "gemini_model": settings.GEMINI_MODEL,
        "ollama_base_url": settings.OLLAMA_BASE_URL,
        "ollama_model": settings.OLLAMA_MODEL,
    }


def update_user_settings(new_settings: dict) -> dict:
    """Update user settings. Only provided keys are updated."""
    current = _load_user_settings()
    for key in [
        "ai_provider", "openai_api_key", "openai_model",
        "gemini_api_key", "gemini_model",
        "ollama_base_url", "ollama_model",
    ]:
        if key in new_settings and new_settings[key] is not None:
            value = new_settings[key].strip() if isinstance(new_settings[key], str) else new_settings[key]
            if value:
                current[key] = value
    _save_user_settings(current)
    return get_all_user_settings()


def _mask_key(key: str) -> str:
    """Mask API key for display: show first 4 and last 4 chars."""
    if not key or key.startswith("your-"):
        return ""
    if len(key) <= 10:
        return "****"
    return key[:4] + "****" + key[-4:]
