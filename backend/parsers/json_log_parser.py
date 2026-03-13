import json
import re
from typing import Optional

from parsers.base_parser import BaseLogParser, ParsedLogEntry

LEVEL_NORMALIZE = {
    "TRACE": "DEBUG", "trace": "DEBUG",
    "DEBUG": "DEBUG", "debug": "DEBUG",
    "INFO": "INFO", "info": "INFO", "information": "INFO",
    "NOTICE": "INFO", "notice": "INFO",
    "WARN": "WARNING", "warn": "WARNING", "WARNING": "WARNING", "warning": "WARNING",
    "ERR": "ERROR", "err": "ERROR", "ERROR": "ERROR", "error": "ERROR",
    "FATAL": "CRITICAL", "fatal": "CRITICAL", "CRITICAL": "CRITICAL", "critical": "CRITICAL",
    "PANIC": "CRITICAL", "panic": "CRITICAL", "EMERG": "CRITICAL", "emerg": "CRITICAL",
}

LEVEL_FIELDS = ["level", "severity", "log_level", "loglevel", "log.level", "priority"]
MESSAGE_FIELDS = ["message", "msg", "text", "error", "err", "description", "body"]
TIMESTAMP_FIELDS = ["timestamp", "time", "ts", "datetime", "@timestamp", "date", "created"]
SOURCE_FIELDS = ["source", "logger", "module", "component", "service", "name", "caller", "class"]


def _find_field(obj: dict, candidates: list[str]) -> Optional[str]:
    """Find the first matching field from candidates in the dict."""
    for key in candidates:
        if key in obj:
            return str(obj[key])
        for k, v in obj.items():
            if k.lower() == key.lower():
                return str(v)
    return None


class JsonLogParser(BaseLogParser):
    name = "json"

    def can_parse(self, sample_lines: list[str]) -> float:
        json_count = 0
        total = min(len(sample_lines), 10)
        for line in sample_lines[:10]:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
                if isinstance(obj, dict):
                    json_count += 1
            except (json.JSONDecodeError, ValueError):
                pass
        return json_count / total if total > 0 else 0.0

    def parse_line(self, line: str, line_number: int) -> Optional[ParsedLogEntry]:
        line = line.strip()
        if not line:
            return None
        try:
            obj = json.loads(line)
        except (json.JSONDecodeError, ValueError):
            return None

        if not isinstance(obj, dict):
            return None

        raw_level = _find_field(obj, LEVEL_FIELDS) or "INFO"
        level = LEVEL_NORMALIZE.get(raw_level, LEVEL_NORMALIZE.get(raw_level.upper(), "INFO"))
        message = _find_field(obj, MESSAGE_FIELDS) or json.dumps(obj, ensure_ascii=False)[:200]
        timestamp = _find_field(obj, TIMESTAMP_FIELDS)
        source = _find_field(obj, SOURCE_FIELDS)

        return ParsedLogEntry(
            line_number=line_number,
            timestamp=timestamp,
            level=level,
            source=source,
            message=message,
            raw_line=line[:500],
        )

    def parse_file(self, content: str) -> list[ParsedLogEntry]:
        """Handle both JSON-lines and single JSON array formats."""
        content = content.strip()

        # Try as JSON array first
        if content.startswith("["):
            try:
                arr = json.loads(content)
                if isinstance(arr, list):
                    entries = []
                    for i, obj in enumerate(arr, start=1):
                        if isinstance(obj, dict):
                            line_str = json.dumps(obj, ensure_ascii=False)
                            entry = self.parse_line(line_str, i)
                            if entry:
                                entries.append(entry)
                    if entries:
                        return entries
            except (json.JSONDecodeError, ValueError):
                pass

        # Fall back to line-by-line (JSON Lines / NDJSON)
        return super().parse_file(content)
