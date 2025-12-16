"""
Data models for E501 string literal fixer.

This module defines the core data structures used throughout the E501 fixer,
primarily the StringLiteral dataclass that represents extracted string metadata.

Reference: ADR-018 - E501 String Literal Fixer Architecture
"""

from dataclasses import dataclass


@dataclass
class StringLiteral:
    """Metadata about an extracted string literal.

    This dataclass stores information about a string literal found in source code,
    including its type (regular, f-string, raw, etc.), quote style, content, and
    location information for error reporting.

    Attributes:
        prefix: String prefix (empty string, 'f', 'r', 'b', 'rf', 'br', etc.)
        quote_char: Quote character used: '"' or "'"
        content: The actual string content (excluding quotes and prefix)
        line_number: Line number where string starts (1-indexed)
        col_start: Column where string starts (0-indexed)
        col_end: Column where string ends (0-indexed)
    """

    prefix: str
    quote_char: str
    content: str
    line_number: int
    col_start: int
    col_end: int

    @property
    def is_fstring(self) -> bool:
        """Check if this is an f-string literal.

        Returns:
            True if prefix contains 'f' (case-insensitive)
        """
        return "f" in self.prefix.lower()

    @property
    def is_raw(self) -> bool:
        """Check if this is a raw string literal.

        Returns:
            True if prefix contains 'r' (case-insensitive)
        """
        return "r" in self.prefix.lower()

    @property
    def is_byte(self) -> bool:
        """Check if this is a byte string literal.

        Returns:
            True if prefix contains 'b' (case-insensitive)
        """
        return "b" in self.prefix.lower()

    @property
    def is_triple_quoted(self) -> bool:
        """Check if this is a triple-quoted string literal.

        Returns:
            True if quote_char is triple-quoted (triple-quoted strings)
        """
        return len(self.quote_char) == 3

    def reconstructed_literal(self) -> str:
        """Reconstruct the original string literal from components.

        Returns:
            String in format: {prefix}{quote_char}{content}{quote_char}
        """
        return f"{self.prefix}{self.quote_char}{self.content}{self.quote_char}"


class ProcessResult:
    """Result of processing a single file.

    Attributes:
        filepath: Path to the processed file
        lines_processed: Total number of lines in file
        violations_found: Number of E501 violations identified
        fixes_applied: Number of strings actually wrapped
        errors: List of errors encountered during processing
    """

    def __init__(self, filepath: str):
        """Initialize a ProcessResult.

        Args:
            filepath: Path to the file being processed
        """
        self.filepath = filepath
        self.lines_processed = 0
        self.violations_found = 0
        self.fixes_applied = 0
        self.errors: list[str] = []

    def to_dict(self) -> dict[str, object]:
        """Convert result to dictionary.

        Returns:
            Dictionary representation of result
        """
        return {
            "filepath": self.filepath,
            "lines_processed": self.lines_processed,
            "violations_found": self.violations_found,
            "fixes_applied": self.fixes_applied,
            "errors": self.errors,
        }


class DirectoryResult:
    """Result of processing a directory.

    Aggregates results from processing multiple files.

    Attributes:
        root_path: Root directory that was processed
        files_processed: Number of files processed
        total_lines: Total number of lines across all files
        total_violations: Total E501 violations found
        total_fixes: Total wraps applied
        file_results: List of ProcessResult for each file
    """

    def __init__(self, root_path: str):
        """Initialize a DirectoryResult.

        Args:
            root_path: Root directory being processed
        """
        self.root_path = root_path
        self.files_processed = 0
        self.total_lines = 0
        self.total_violations = 0
        self.total_fixes = 0
        self.file_results: list[ProcessResult] = []

    def add_file_result(self, result: ProcessResult) -> None:
        """Add a file result to the aggregation.

        Args:
            result: ProcessResult from a single file
        """
        self.file_results.append(result)
        self.files_processed += 1
        self.total_lines += result.lines_processed
        self.total_violations += result.violations_found
        self.total_fixes += result.fixes_applied

    def to_dict(self) -> dict[str, object]:
        """Convert result to dictionary.

        Returns:
            Dictionary representation of result
        """
        return {
            "root_path": self.root_path,
            "files_processed": self.files_processed,
            "total_lines": self.total_lines,
            "total_violations": self.total_violations,
            "total_fixes": self.total_fixes,
            "file_results": [r.to_dict() for r in self.file_results],
        }
