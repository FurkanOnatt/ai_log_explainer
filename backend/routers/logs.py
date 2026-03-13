import os
import uuid
from datetime import datetime

from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session

from config import settings
from database import get_db, LogFile, LogEntry
from analyzers.severity_analyzer import analyze_log

router = APIRouter()


@router.post("/upload")
async def upload_log(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Upload a log file and run initial analysis. Accepts all text-based file formats."""
    if not file.filename:
        raise HTTPException(status_code=400, detail="Dosya adı boş olamaz")

    content_bytes = await file.read()

    if not content_bytes:
        raise HTTPException(status_code=400, detail="Dosya boş")

    # Try multiple encodings to support all text file types
    content = None
    for encoding in ["utf-8", "utf-8-sig", "latin-1", "cp1254", "iso-8859-9", "ascii"]:
        try:
            content = content_bytes.decode(encoding)
            break
        except (UnicodeDecodeError, LookupError):
            continue

    if content is None:
        raise HTTPException(
            status_code=400,
            detail="Dosya okunamadı. Lütfen metin tabanlı bir dosya yükleyin (binary dosyalar desteklenmez).",
        )

    unique_name = f"{uuid.uuid4().hex}_{file.filename}"
    upload_dir = settings.UPLOAD_DIR
    os.makedirs(upload_dir, exist_ok=True)
    file_path = os.path.join(upload_dir, unique_name)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)

    result = analyze_log(content)

    db_file = LogFile(
        filename=unique_name,
        original_name=file.filename,
        file_size=len(content_bytes),
        log_type=result.log_type,
        total_lines=result.total_lines,
        error_count=result.error_count,
        critical_count=result.critical_count,
        warning_count=result.warning_count,
        uploaded_at=datetime.utcnow(),
    )
    db.add(db_file)
    db.flush()

    for entry in result.entries:
        db_entry = LogEntry(
            log_file_id=db_file.id,
            line_number=entry.line_number,
            timestamp=entry.timestamp,
            level=entry.level,
            source=entry.source,
            message=entry.message,
            raw_line=entry.raw_line,
        )
        db.add(db_entry)

    db.commit()
    db.refresh(db_file)

    return {
        "id": db_file.id,
        "filename": db_file.original_name,
        "log_type": result.log_type,
        "total_lines": result.total_lines,
        "error_count": result.error_count,
        "critical_count": result.critical_count,
        "warning_count": result.warning_count,
        "info_count": result.info_count,
        "level_distribution": result.level_distribution,
        "error_groups": [
            {
                "pattern": g.pattern,
                "count": g.count,
                "level": g.level,
                "first_seen": g.first_seen,
                "last_seen": g.last_seen,
            }
            for g in result.error_groups
        ],
    }


@router.get("/")
def list_logs(db: Session = Depends(get_db)):
    """List all uploaded log files."""
    files = db.query(LogFile).order_by(LogFile.uploaded_at.desc()).all()
    return [
        {
            "id": f.id,
            "filename": f.original_name,
            "log_type": f.log_type,
            "file_size": f.file_size,
            "total_lines": f.total_lines,
            "error_count": f.error_count,
            "critical_count": f.critical_count,
            "warning_count": f.warning_count,
            "uploaded_at": f.uploaded_at.isoformat() if f.uploaded_at else None,
        }
        for f in files
    ]


@router.get("/{log_id}")
def get_log_detail(log_id: int, db: Session = Depends(get_db)):
    """Get detailed info about a specific log file."""
    log_file = db.query(LogFile).filter(LogFile.id == log_id).first()
    if not log_file:
        raise HTTPException(status_code=404, detail="Log dosyası bulunamadı")

    entries = (
        db.query(LogEntry)
        .filter(LogEntry.log_file_id == log_id)
        .order_by(LogEntry.line_number)
        .all()
    )

    return {
        "id": log_file.id,
        "filename": log_file.original_name,
        "log_type": log_file.log_type,
        "total_lines": log_file.total_lines,
        "error_count": log_file.error_count,
        "critical_count": log_file.critical_count,
        "warning_count": log_file.warning_count,
        "uploaded_at": log_file.uploaded_at.isoformat() if log_file.uploaded_at else None,
        "entries": [
            {
                "id": e.id,
                "line_number": e.line_number,
                "timestamp": e.timestamp,
                "level": e.level,
                "source": e.source,
                "message": e.message,
            }
            for e in entries
        ],
    }


@router.get("/{log_id}/errors")
def get_log_errors(log_id: int, db: Session = Depends(get_db)):
    """Get only error/critical entries from a log file."""
    log_file = db.query(LogFile).filter(LogFile.id == log_id).first()
    if not log_file:
        raise HTTPException(status_code=404, detail="Log dosyası bulunamadı")

    entries = (
        db.query(LogEntry)
        .filter(
            LogEntry.log_file_id == log_id,
            LogEntry.level.in_(["CRITICAL", "ERROR", "WARNING"]),
        )
        .order_by(LogEntry.line_number)
        .all()
    )

    return [
        {
            "id": e.id,
            "line_number": e.line_number,
            "timestamp": e.timestamp,
            "level": e.level,
            "source": e.source,
            "message": e.message,
        }
        for e in entries
    ]
