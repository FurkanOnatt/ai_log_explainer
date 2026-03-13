import csv
import io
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
    "PANIC": "CRITICAL", "panic": "CRITICAL",
}

LEVEL_HEADERS = ["level", "severity", "log_level", "loglevel", "priority", "type"]
MESSAGE_HEADERS = ["message", "msg", "text", "error", "description", "details", "body"]
TIMESTAMP_HEADERS = ["timestamp", "time", "ts", "datetime", "date", "created", "logged_at"]
SOURCE_HEADERS = ["source", "logger", "module", "component", "service", "origin", "class"]


def _find_col(headers: list[str], candidates: list[str]) -> int:
    """Find column index matching any candidate name."""
    lower_headers = [h.lower().strip() for h in headers]
    for c in candidates:
        if c.lower() in lower_headers:
            return lower_headers.index(c.lower())
    return -1


class CsvLogParser(BaseLogParser):
    name = "csv"

    def can_parse(self, sample_lines: list[str]) -> float:
        if not sample_lines:
            return 0.0

        # Check if first line looks like a CSV header with log-related columns
        first_line = sample_lines[0].lower()
        csv_indicators = 0
        for keyword in ["level", "severity", "message", "timestamp", "time", "error", "log"]:
            if keyword in first_line:
                csv_indicators += 1

        # Check for consistent comma/semicolon/tab separation
        try:
            dialect = csv.Sniffer().sniff(sample_lines[0])
            if csv_indicators >= 2:
                return 0.85
            # Has CSV structure but not clear log headers
            if len(sample_lines) > 1:
                reader = csv.reader(io.StringIO("\n".join(sample_lines[:5])), dialect)
                rows = list(reader)
                if len(rows) > 1 and all(len(r) == len(rows[0]) for r in rows):
                    return 0.3
        except csv.Error:
            pass

        if "," in first_line and csv_indicators >= 2:
            return 0.7

        return 0.0

    def parse_line(self, line: str, line_number: int) -> Optional[ParsedLogEntry]:
        # CSV parsing is done at file level
        return None

    def parse_file(self, content: str) -> list[ParsedLogEntry]:
        """Parse entire CSV file."""
        entries = []
        content = content.strip()
        if not content:
            return entries

        try:
            dialect = csv.Sniffer().sniff(content[:2048])
        except csv.Error:
            dialect = csv.excel

        reader = csv.reader(io.StringIO(content), dialect)
        rows = list(reader)
        if len(rows) < 2:
            return entries

        headers = rows[0]
        level_col = _find_col(headers, LEVEL_HEADERS)
        msg_col = _find_col(headers, MESSAGE_HEADERS)
        ts_col = _find_col(headers, TIMESTAMP_HEADERS)
        src_col = _find_col(headers, SOURCE_HEADERS)

        # If no message column found, use all non-matched columns as message
        for i, row in enumerate(rows[1:], start=2):
            if not row or all(not cell.strip() for cell in row):
                continue

            raw_level = row[level_col].strip() if level_col >= 0 and level_col < len(row) else ""
            level = LEVEL_NORMALIZE.get(raw_level, LEVEL_NORMALIZE.get(raw_level.upper(), "INFO")) if raw_level else "INFO"

            if msg_col >= 0 and msg_col < len(row):
                message = row[msg_col].strip()
            else:
                # Combine non-timestamp, non-level, non-source columns
                skip = {level_col, ts_col, src_col}
                message = " | ".join(
                    row[j].strip() for j in range(len(row))
                    if j not in skip and row[j].strip()
                )

            timestamp = row[ts_col].strip() if ts_col >= 0 and ts_col < len(row) else None
            source = row[src_col].strip() if src_col >= 0 and src_col < len(row) else None

            raw_line = dialect.delimiter.join(row) if hasattr(dialect, 'delimiter') else ",".join(row)

            entries.append(ParsedLogEntry(
                line_number=i,
                timestamp=timestamp,
                level=level,
                source=source,
                message=message,
                raw_line=raw_line[:500],
            ))

        return entries
