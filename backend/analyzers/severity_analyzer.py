from dataclasses import dataclass, field
from collections import Counter

import re
from typing import Optional

from parsers.base_parser import BaseLogParser, ParsedLogEntry
from parsers.syslog_parser import SyslogParser
from parsers.nginx_parser import NginxParser
from parsers.app_log_parser import AppLogParser
from parsers.json_log_parser import JsonLogParser
from parsers.csv_log_parser import CsvLogParser

SEVERITY_ORDER = {
    "CRITICAL": 5,
    "ERROR": 4,
    "WARNING": 3,
    "INFO": 2,
    "DEBUG": 1,
}

ALL_PARSERS = [JsonLogParser(), CsvLogParser(), AppLogParser(), NginxParser(), SyslogParser()]


class FallbackParser(BaseLogParser):
    """Last-resort parser: treats every line as a log entry with keyword-based level detection."""
    name = "generic"

    LEVEL_KEYWORDS = {
        "CRITICAL": ["critical", "fatal", "panic", "emergency", "emerg"],
        "ERROR": ["error", "err", "fail", "failed", "failure", "exception", "traceback", "segfault", "denied", "refused"],
        "WARNING": ["warning", "warn", "deprecated", "timeout", "slow", "retry"],
    }

    def can_parse(self, sample_lines: list[str]) -> float:
        return 0.05

    def _detect_level(self, line: str) -> str:
        lower = line.lower()
        for level, keywords in self.LEVEL_KEYWORDS.items():
            for kw in keywords:
                if kw in lower:
                    return level
        return "INFO"

    def parse_line(self, line: str, line_number: int) -> Optional[ParsedLogEntry]:
        line = line.strip()
        if not line:
            return None

        # Try to extract a timestamp from the beginning
        ts_match = re.match(
            r"^[\[\(]?(\d{4}[-/]\d{2}[-/]\d{2}[\sT]\d{2}:\d{2}:\d{2}[^\]\)]*?)[\]\)]?\s*",
            line,
        )
        timestamp = ts_match.group(1).strip() if ts_match else None
        message = line[ts_match.end():].strip() if ts_match else line

        return ParsedLogEntry(
            line_number=line_number,
            timestamp=timestamp,
            level=self._detect_level(line),
            source=None,
            message=message,
            raw_line=line[:500],
        )


@dataclass
class ErrorGroup:
    pattern: str
    count: int
    level: str
    entries: list[ParsedLogEntry] = field(default_factory=list)
    first_seen: str = ""
    last_seen: str = ""


@dataclass
class AnalysisResult:
    log_type: str
    total_lines: int
    entries: list[ParsedLogEntry]
    error_count: int
    critical_count: int
    warning_count: int
    info_count: int
    level_distribution: dict[str, int]
    error_groups: list[ErrorGroup]
    critical_entries: list[ParsedLogEntry]


def detect_parser(content: str):
    """Auto-detect the best parser for the log content."""
    lines = content.strip().split("\n")[:20]
    best_parser = None
    best_score = 0.0

    for parser in ALL_PARSERS:
        score = parser.can_parse(lines)
        if score > best_score:
            best_score = score
            best_parser = parser

    if best_parser and best_score > 0.2:
        return best_parser

    # Fallback: parse every line with keyword-based level detection
    return FallbackParser()


def _simplify_message(msg: str) -> str:
    """Simplify an error message for grouping similar errors."""
    import re
    simplified = re.sub(r"\d+\.\d+\.\d+\.\d+", "<IP>", msg)
    simplified = re.sub(r"\d{4}[-/]\d{2}[-/]\d{2}", "<DATE>", simplified)
    simplified = re.sub(r"\d{2}:\d{2}:\d{2}", "<TIME>", simplified)
    simplified = re.sub(r"/[\w/.-]+", "<PATH>", simplified)
    simplified = re.sub(r"\b\d{4,}\b", "<NUM>", simplified)
    simplified = re.sub(r"\b0x[0-9a-fA-F]+\b", "<HEX>", simplified)
    return simplified[:120]


def analyze_log(content: str) -> AnalysisResult:
    """Full analysis pipeline: detect format, parse, classify, group."""
    parser = detect_parser(content)
    entries = parser.parse_file(content)

    level_counts = Counter(e.level for e in entries)

    critical_entries = sorted(
        [e for e in entries if e.level in ("CRITICAL", "ERROR")],
        key=lambda e: SEVERITY_ORDER.get(e.level, 0),
        reverse=True,
    )

    # Group similar errors
    groups_map: dict[str, ErrorGroup] = {}
    for entry in entries:
        if entry.level in ("CRITICAL", "ERROR", "WARNING"):
            pattern = _simplify_message(entry.message)
            if pattern not in groups_map:
                groups_map[pattern] = ErrorGroup(
                    pattern=pattern,
                    count=0,
                    level=entry.level,
                    entries=[],
                    first_seen=entry.timestamp or "",
                )
            group = groups_map[pattern]
            group.count += 1
            group.last_seen = entry.timestamp or ""
            if len(group.entries) < 5:
                group.entries.append(entry)
            if SEVERITY_ORDER.get(entry.level, 0) > SEVERITY_ORDER.get(group.level, 0):
                group.level = entry.level

    error_groups = sorted(
        groups_map.values(),
        key=lambda g: (SEVERITY_ORDER.get(g.level, 0), g.count),
        reverse=True,
    )

    total_lines = len(content.strip().split("\n"))

    return AnalysisResult(
        log_type=parser.name,
        total_lines=total_lines,
        entries=entries,
        error_count=level_counts.get("ERROR", 0),
        critical_count=level_counts.get("CRITICAL", 0),
        warning_count=level_counts.get("WARNING", 0),
        info_count=level_counts.get("INFO", 0),
        level_distribution=dict(level_counts),
        error_groups=error_groups,
        critical_entries=critical_entries,
    )
