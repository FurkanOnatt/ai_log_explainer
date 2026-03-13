from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database import get_db, LogEntry, AIExplanation as AIExplanationModel
from config import settings
from ai.openai_provider import OpenAIProvider
from ai.gemini_provider import GeminiProvider
from ai.ollama_provider import OllamaProvider

router = APIRouter()

PROVIDERS = {
    "openai": OpenAIProvider,
    "gemini": GeminiProvider,
    "ollama": OllamaProvider,
}


class ExplainRequest(BaseModel):
    entry_id: int
    provider: str | None = None


class BulkExplainRequest(BaseModel):
    log_file_id: int
    provider: str | None = None
    max_entries: int = 10


def get_provider(provider_name: str | None = None):
    name = provider_name or settings.AI_PROVIDER
    if name not in PROVIDERS:
        raise HTTPException(
            status_code=400,
            detail=f"Desteklenmeyen AI provider: {name}. Seçenekler: {list(PROVIDERS.keys())}",
        )
    return PROVIDERS[name]()


@router.post("/explain")
async def explain_entry(req: ExplainRequest, db: Session = Depends(get_db)):
    """Get AI explanation for a specific log entry."""
    entry = db.query(LogEntry).filter(LogEntry.id == req.entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Log kaydı bulunamadı")

    existing = (
        db.query(AIExplanationModel)
        .filter(AIExplanationModel.log_entry_id == entry.id)
        .first()
    )
    if existing:
        return {
            "entry_id": entry.id,
            "what_happened": existing.what_happened,
            "why_happened": existing.why_happened,
            "what_to_do": existing.what_to_do,
            "provider": existing.provider,
            "cached": True,
        }

    provider = get_provider(req.provider)
    available = await provider.is_available()
    if not available:
        raise HTTPException(
            status_code=503,
            detail=f"{provider.name} şu anda kullanılamıyor. Ayarlarınızı kontrol edin.",
        )

    # Gather context (surrounding log lines)
    context_entries = (
        db.query(LogEntry)
        .filter(
            LogEntry.log_file_id == entry.log_file_id,
            LogEntry.line_number.between(entry.line_number - 3, entry.line_number + 3),
        )
        .order_by(LogEntry.line_number)
        .all()
    )
    context = "\n".join(
        f"[{e.level}] {e.message}" for e in context_entries if e.id != entry.id
    )

    result = await provider.explain(
        level=entry.level,
        message=entry.message,
        source=entry.source or "",
        context=context,
    )

    db_explanation = AIExplanationModel(
        log_entry_id=entry.id,
        provider=result.provider,
        what_happened=result.what_happened,
        why_happened=result.why_happened,
        what_to_do=result.what_to_do,
    )
    db.add(db_explanation)
    db.commit()

    return {
        "entry_id": entry.id,
        "what_happened": result.what_happened,
        "why_happened": result.why_happened,
        "what_to_do": result.what_to_do,
        "provider": result.provider,
        "cached": False,
    }


@router.post("/explain-bulk")
async def explain_bulk(req: BulkExplainRequest, db: Session = Depends(get_db)):
    """Get AI explanations for top critical/error entries of a log file."""
    entries = (
        db.query(LogEntry)
        .filter(
            LogEntry.log_file_id == req.log_file_id,
            LogEntry.level.in_(["CRITICAL", "ERROR"]),
        )
        .order_by(LogEntry.line_number)
        .limit(req.max_entries)
        .all()
    )

    if not entries:
        return {"explanations": [], "message": "Kritik hata bulunamadı"}

    provider = get_provider(req.provider)
    available = await provider.is_available()
    if not available:
        raise HTTPException(
            status_code=503,
            detail=f"{provider.name} şu anda kullanılamıyor.",
        )

    results = []
    for entry in entries:
        existing = (
            db.query(AIExplanationModel)
            .filter(AIExplanationModel.log_entry_id == entry.id)
            .first()
        )
        if existing:
            results.append({
                "entry_id": entry.id,
                "level": entry.level,
                "message": entry.message,
                "what_happened": existing.what_happened,
                "why_happened": existing.why_happened,
                "what_to_do": existing.what_to_do,
                "provider": existing.provider,
                "cached": True,
            })
            continue

        result = await provider.explain(
            level=entry.level,
            message=entry.message,
            source=entry.source or "",
        )

        db_explanation = AIExplanationModel(
            log_entry_id=entry.id,
            provider=result.provider,
            what_happened=result.what_happened,
            why_happened=result.why_happened,
            what_to_do=result.what_to_do,
        )
        db.add(db_explanation)

        results.append({
            "entry_id": entry.id,
            "level": entry.level,
            "message": entry.message,
            "what_happened": result.what_happened,
            "why_happened": result.why_happened,
            "what_to_do": result.what_to_do,
            "provider": result.provider,
            "cached": False,
        })

    db.commit()
    return {"explanations": results}


@router.get("/providers")
async def list_providers():
    """List available AI providers and their status."""
    statuses = []
    for name, cls in PROVIDERS.items():
        p = cls()
        available = await p.is_available()
        statuses.append({
            "name": name,
            "available": available,
            "is_default": name == settings.AI_PROVIDER,
        })
    return statuses
