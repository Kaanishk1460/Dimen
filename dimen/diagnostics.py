from dataclasses import dataclass, field
from typing import Literal

Severity = Literal["error", "warning"]

@dataclass(frozen=True, slots=True)
class SourceSpan:
    """Represents a span of source code in a file."""
    file: str
    line: int
    col: int
    end_col: int

    def merge(self, other: "SourceSpan") -> "SourceSpan":
        """Merges two SourceSpans"""
        if self.line == other.line:
            return SourceSpan(
                file=self.file,
                line=self.line,
                col=min(self.col, other.col),
                end_col=max(self.end_col, other.end_col),
            )
        return SourceSpan(
            file=self.file,
            line=self.line,
            col=self.col,
            end_col=self.end_col
        )

@dataclass(frozen=True, slots=True)
class Diagnostic:
    severity: Severity
    message: str
    span: SourceSpan


@dataclass(slots=True)
class DiagnosticBag:
    """Collects errors and warnings across passes without stopping on the first issue."""
    items: list[Diagnostic] = field(default_factory=list)

    def error(self, message: str, span: SourceSpan) -> None:
        """Adds an error diagnostic to the bag."""
        self.items.append(Diagnostic("error", message, span))

    def warning(self, message: str, span: SourceSpan) -> None:
        """Adds a warning diagnostic to the bag."""
        self.items.append(Diagnostic("warning", message, span))

    @property
    def has_errors(self) -> bool:
        return any(d.severity == "error" for d in self.items)

    def format_all(self, source: str) -> str:
        lines = source.splitlines()
        out: list[str] = []
        for d in self.items:
            header = f"{d.severity}: {d.message}"
            location = f"--> {d.span.file}:{d.span.line}:{d.span.col}"
            out.append(header)
            out.append(location)
            if 1 <= d.span.line <= len(lines):
                src_line = lines[d.span.line - 1]
                gutter = str(d.span.line)
                pad = " " * len(gutter)
                caret_offset = " " * max(0, d.span.col - 1)
                caret_width = max(1, d.span.end_col - d.span.col)
                out.append(f"  {pad} |")
                out.append(f"  {gutter} | {src_line}")
                out.append(f"  {pad} | {caret_offset}{'^' * caret_width}")
        return "\n".join(out)