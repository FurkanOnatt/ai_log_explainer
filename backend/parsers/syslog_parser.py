import re
from typing import Optional

from parsers.base_parser import BaseLogParser, ParsedLogEntry

SYSLOG_PATTERN = re.compile(
    r"^(?P<timestamp>\w{3}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2})\s+"
    r"(?P<host>\S+)\s+"
    r"(?P<source>\S+?)(?:\[(?P<pid>\d+)\])?:\s+"
    r"(?P<message>.+)$"
)

SYSLOG_ISO_PATTERN = re.compile(
    r"^(?P<timestamp>\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})?)\s+"
    r"(?P<host>\S+)\s+"
    r"(?P<source>\S+?)(?:\[(?P<pid>\d+)\])?:\s+"
    r"(?P<message>.+)$"
)

LEVEL_KEYWORDS = {
    "CRITICAL": ["critical", "fatal", "panic", "emergency", "emerg"],
    "ERROR": ["error", "err", "fail", "failed", "failure", "segfault", "denied"],
    "WARNING": ["warning", "warn", "deprecated"],
    "INFO": ["info", "notice", "started", "loaded", "listening"],
    "DEBUG": ["debug", "trace"],
}


def detect_level(message: str) -> str:
    msg_lower = message.lower()
    for level, keywords in LEVEL_KEYWORDS.items():
        for kw in keywords:
            if kw in msg_lower:
                return level
    return "INFO"


class SyslogParser(BaseLogParser):
    name = "syslog"

    def can_parse(self, sample_lines: list[str]) -> float:
        matches = 0
        for line in sample_lines[:10]:
            if SYSLOG_PATTERN.match(line) or SYSLOG_ISO_PATTERN.match(line):
                matches += 1
        return matches / min(len(sample_lines), 10) if sample_lines else 0.0

    def parse_line(self, line: str, line_number: int) -> Optional[ParsedLogEntry]:
        for pattern in [SYSLOG_PATTERN, SYSLOG_ISO_PATTERN]:
            match = pattern.match(line)
            if match:
                groups = match.groupdict()
                message = groups.get("message", "")
                return ParsedLogEntry(
                    line_number=line_number,
                    timestamp=groups.get("timestamp"),
                    level=detect_level(message),
                    source=groups.get("source"),
                    message=message,
                    raw_line=line,
                )
        return None
