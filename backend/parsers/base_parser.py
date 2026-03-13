from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ParsedLogEntry:
    line_number: int
    timestamp: Optional[str] = None
    level: str = "INFO"
    source: Optional[str] = None
    message: str = ""
    raw_line: str = ""


class BaseLogParser(ABC):
    """Base class for all log parsers."""

    name: str = "base"

    @abstractmethod
    def can_parse(self, sample_lines: list[str]) -> float:
        """Return confidence score (0.0-1.0) that this parser can handle the log format."""
        pass

    @abstractmethod
    def parse_line(self, line: str, line_number: int) -> Optional[ParsedLogEntry]:
        """Parse a single log line into a structured entry."""
        pass

    def parse_file(self, content: str) -> list[ParsedLogEntry]:
        """Parse entire file content into list of entries."""
        entries = []
        lines = content.strip().split("\n")
        for i, line in enumerate(lines, start=1):
            line = line.strip()
            if not line:
                continue
            entry = self.parse_line(line, i)
            if entry:
                entries.append(entry)
        return entries
