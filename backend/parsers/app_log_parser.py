import re
from typing import Optional

from parsers.base_parser import BaseLogParser, ParsedLogEntry

# Python logging: 2024-01-15 10:30:45,123 - module - ERROR - message
PYTHON_LOG_PATTERN = re.compile(
    r"^(?P<timestamp>\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}[,\.]\d{3})\s+"
    r"[-–]\s*(?P<source>\S+)\s*[-–]\s*"
    r"(?P<level>DEBUG|INFO|WARNING|WARN|ERROR|CRITICAL|FATAL)\s*[-–]\s*"
    r"(?P<message>.+)$",
    re.IGNORECASE,
)

# Java/Spring: 2024-01-15 10:30:45.123  INFO 12345 --- [main] c.e.MyClass : message
JAVA_LOG_PATTERN = re.compile(
    r"^(?P<timestamp>\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}\.\d{3})\s+"
    r"(?P<level>TRACE|DEBUG|INFO|WARN|ERROR|FATAL)\s+"
    r"(?P<pid>\d+)\s+---\s+"
    r"\[\s*(?P<thread>[^\]]+)\]\s+"
    r"(?P<source>\S+)\s*:\s*"
    r"(?P<message>.+)$",
    re.IGNORECASE,
)

# .NET / Generic: [2024-01-15 10:30:45 ERR] message
DOTNET_LOG_PATTERN = re.compile(
    r"^\[(?P<timestamp>\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}(?:\.\d+)?)\s+"
    r"(?P<level>DBG|INF|WRN|ERR|FTL|VRB|DEBUG|INFO|WARNING|WARN|ERROR|FATAL|CRITICAL)\]?\s*"
    r"(?P<message>.+)$",
    re.IGNORECASE,
)

# Generic: any line with a level keyword
GENERIC_LOG_PATTERN = re.compile(
    r"^(?P<timestamp>\d{4}[-/]\d{2}[-/]\d{2}[\sT]\d{2}:\d{2}:\d{2}(?:[,\.]\d+)?(?:Z|[+-]\d{2}:?\d{2})?)\s+"
    r"[\[\(]?(?P<level>TRACE|DEBUG|INFO|NOTICE|WARNING|WARN|ERROR|ERR|CRITICAL|FATAL|CRIT|EMERG|ALERT|PANIC)[\]\)]?\s+"
    r"(?:[\[\(]?(?P<source>[^\]\)]+?)[\]\)]?\s+)?"
    r"(?P<message>.+)$",
    re.IGNORECASE,
)

LEVEL_NORMALIZE = {
    "TRACE": "DEBUG",
    "DBG": "DEBUG",
    "VRB": "DEBUG",
    "DEBUG": "DEBUG",
    "INF": "INFO",
    "INFO": "INFO",
    "NOTICE": "INFO",
    "WRN": "WARNING",
    "WARN": "WARNING",
    "WARNING": "WARNING",
    "ERR": "ERROR",
    "ERROR": "ERROR",
    "FTL": "CRITICAL",
    "FATAL": "CRITICAL",
    "CRIT": "CRITICAL",
    "CRITICAL": "CRITICAL",
    "EMERG": "CRITICAL",
    "ALERT": "CRITICAL",
    "PANIC": "CRITICAL",
}


class AppLogParser(BaseLogParser):
    name = "application"

    def can_parse(self, sample_lines: list[str]) -> float:
        matches = 0
        total = min(len(sample_lines), 10)
        for line in sample_lines[:10]:
            for pattern in [PYTHON_LOG_PATTERN, JAVA_LOG_PATTERN, DOTNET_LOG_PATTERN, GENERIC_LOG_PATTERN]:
                if pattern.match(line):
                    matches += 1
                    break
        return matches / total if total > 0 else 0.0

    def parse_line(self, line: str, line_number: int) -> Optional[ParsedLogEntry]:
        for pattern in [PYTHON_LOG_PATTERN, JAVA_LOG_PATTERN, DOTNET_LOG_PATTERN, GENERIC_LOG_PATTERN]:
            match = pattern.match(line)
            if match:
                groups = match.groupdict()
                raw_level = groups.get("level", "INFO").upper()
                return ParsedLogEntry(
                    line_number=line_number,
                    timestamp=groups.get("timestamp"),
                    level=LEVEL_NORMALIZE.get(raw_level, "INFO"),
                    source=groups.get("source"),
                    message=groups.get("message", ""),
                    raw_line=line,
                )
        return None
