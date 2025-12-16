"""
E501 String Literal Fixer - Production-quality tool for wrapping long strings.

This package provides automatic fixing of E501 (line-too-long) violations
in Python string literals using a modular, TDD-driven architecture.

Core components:
- StringLiteralParser: Identifies and extracts string literals
- BreakPointFinder: Finds optimal break points in strings
- StringWrapper: Applies wrapping transformations
- FileProcessor: Orchestrates parsing, wrapping, and file I/O

Usage:
    from e501_fixer import FileProcessor
    from pathlib import Path

    processor = FileProcessor(max_line_length=100)
    result = processor.process_file(Path("example.py"))
    print(f"Fixed {result.fixes_applied} strings")

Reference: ADR-018 - E501 String Literal Fixer Architecture
"""

from .algorithms import BreakPointFinder, StringWrapper
from .errors import (
    E501FixerError,
    FileProcessingError,
    ParseError,
    TransformError,
)
from .models import DirectoryResult, ProcessResult, StringLiteral
from .parser import StringLiteralParser
from .processor import FileProcessor

__all__ = [
    "StringLiteral",
    "ProcessResult",
    "DirectoryResult",
    "StringLiteralParser",
    "BreakPointFinder",
    "StringWrapper",
    "FileProcessor",
    "E501FixerError",
    "ParseError",
    "TransformError",
    "FileProcessingError",
]

__version__ = "0.1.0"
