import re
from typing import Optional

from parsers.base_parser import BaseLogParser, ParsedLogEntry

# Nginx access log (combined format)
NGINX_ACCESS_PATTERN = re.compile(
    r'^(?P<ip>\S+)\s+-\s+\S+\s+'
    r'\[(?P<timestamp>[^\]]+)\]\s+'
    r'"(?P<method>\S+)\s+(?P<path>\S+)\s+\S+"\s+'
    r'(?P<status>\d{3})\s+'
    r'(?P<bytes>\d+)\s+'
    r'"(?P<referer>[^"]*)"\s+'
    r'"(?P<user_agent>[^"]*)"'
)

# Nginx error log
NGINX_ERROR_PATTERN = re.compile(
    r'^(?P<timestamp>\d{4}/\d{2}/\d{2}\s+\d{2}:\d{2}:\d{2})\s+'
    r'\[(?P<level>\w+)\]\s+'
    r'(?P<pid>\d+)#(?P<tid>\d+):\s+'
    r'(?:\*\d+\s+)?'
    r'(?P<message>.+)$'
)

# Apache access log
APACHE_ACCESS_PATTERN = re.compile(
    r'^(?P<ip>\S+)\s+\S+\s+\S+\s+'
    r'\[(?P<timestamp>[^\]]+)\]\s+'
    r'"(?P<method>\S+)\s+(?P<path>\S+)\s+\S+"\s+'
    r'(?P<status>\d{3})\s+'
    r'(?P<bytes>\S+)'
)

NGINX_LEVEL_MAP = {
    "emerg": "CRITICAL",
    "alert": "CRITICAL",
    "crit": "CRITICAL",
    "error": "ERROR",
    "warn": "WARNING",
    "notice": "INFO",
    "info": "INFO",
    "debug": "DEBUG",
}


def status_to_level(status: str) -> str:
    code = int(status)
    if code >= 500:
        return "ERROR"
    if code >= 400:
        return "WARNING"
    return "INFO"


class NginxParser(BaseLogParser):
    name = "nginx"

    def can_parse(self, sample_lines: list[str]) -> float:
        matches = 0
        total = min(len(sample_lines), 10)
        for line in sample_lines[:10]:
            if (NGINX_ACCESS_PATTERN.match(line) or
                    NGINX_ERROR_PATTERN.match(line) or
                    APACHE_ACCESS_PATTERN.match(line)):
                matches += 1
        return matches / total if total > 0 else 0.0

    def parse_line(self, line: str, line_number: int) -> Optional[ParsedLogEntry]:
        # Try nginx error log first
        match = NGINX_ERROR_PATTERN.match(line)
        if match:
            groups = match.groupdict()
            raw_level = groups.get("level", "info").lower()
            return ParsedLogEntry(
                line_number=line_number,
                timestamp=groups.get("timestamp"),
                level=NGINX_LEVEL_MAP.get(raw_level, "INFO"),
                source="nginx",
                message=groups.get("message", ""),
                raw_line=line,
            )

        # Try nginx/apache access log
        for pattern in [NGINX_ACCESS_PATTERN, APACHE_ACCESS_PATTERN]:
            match = pattern.match(line)
            if match:
                groups = match.groupdict()
                status = groups.get("status", "200")
                method = groups.get("method", "")
                path = groups.get("path", "")
                message = f"{method} {path} -> {status}"
                return ParsedLogEntry(
                    line_number=line_number,
                    timestamp=groups.get("timestamp"),
                    level=status_to_level(status),
                    source=f"nginx:{groups.get('ip', '')}",
                    message=message,
                    raw_line=line,
                )

        return None
