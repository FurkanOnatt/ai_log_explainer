from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class AIExplanationResult:
    what_happened: str
    why_happened: str
    what_to_do: str
    provider: str


SYSTEM_PROMPT = """Sen bir sunucu log analiz uzmanısın. Sana bir log hatası verilecek.
Görevin bu hatayı analiz edip Türkçe olarak 3 bölümde açıklamak:

1. **Ne Oldu?** - Hatanın teknik açıklaması (2-3 cümle)
2. **Neden Oldu?** - Olası kök nedenler (madde madde, en az 2 neden)
3. **Ne Yapılmalı?** - Adım adım çözüm önerisi (numaralı adımlar)

Yanıtını şu formatta ver:
NE_OLDU: <açıklama>
NEDEN_OLDU: <nedenler>
NE_YAPILMALI: <çözüm adımları>
"""


def build_user_prompt(level: str, message: str, source: str = "", context: str = "") -> str:
    prompt = f"Log Seviyesi: {level}\nHata Mesajı: {message}"
    if source:
        prompt += f"\nKaynak: {source}"
    if context:
        prompt += f"\nEk Bağlam (çevresindeki log satırları):\n{context}"
    return prompt


def parse_ai_response(text: str, provider_name: str) -> AIExplanationResult:
    """Parse the structured response from AI into sections."""
    what_happened = ""
    why_happened = ""
    what_to_do = ""

    sections = {
        "NE_OLDU:": "what_happened",
        "NEDEN_OLDU:": "why_happened",
        "NE_YAPILMALI:": "what_to_do",
    }

    current_section = None
    current_text = []

    for line in text.split("\n"):
        found_section = False
        for marker, field_name in sections.items():
            if marker in line:
                if current_section:
                    if current_section == "what_happened":
                        what_happened = "\n".join(current_text).strip()
                    elif current_section == "why_happened":
                        why_happened = "\n".join(current_text).strip()
                    elif current_section == "what_to_do":
                        what_to_do = "\n".join(current_text).strip()
                current_section = field_name
                remainder = line.split(marker, 1)[1].strip()
                current_text = [remainder] if remainder else []
                found_section = True
                break
        if not found_section and current_section:
            current_text.append(line)

    if current_section:
        if current_section == "what_happened":
            what_happened = "\n".join(current_text).strip()
        elif current_section == "why_happened":
            why_happened = "\n".join(current_text).strip()
        elif current_section == "what_to_do":
            what_to_do = "\n".join(current_text).strip()

    if not what_happened and not why_happened and not what_to_do:
        parts = text.split("\n\n")
        if len(parts) >= 3:
            what_happened = parts[0].strip()
            why_happened = parts[1].strip()
            what_to_do = parts[2].strip()
        else:
            what_happened = text.strip()
            why_happened = "Analiz tamamlanamadı."
            what_to_do = "Lütfen log mesajını manuel olarak inceleyin."

    return AIExplanationResult(
        what_happened=what_happened,
        why_happened=why_happened,
        what_to_do=what_to_do,
        provider=provider_name,
    )


class BaseAIProvider(ABC):
    name: str = "base"

    @abstractmethod
    async def explain(self, level: str, message: str, source: str = "", context: str = "") -> AIExplanationResult:
        pass

    @abstractmethod
    async def is_available(self) -> bool:
        pass
