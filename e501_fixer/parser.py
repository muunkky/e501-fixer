"""
String literal parser for E501 fixer.

This module provides StringLiteralParser - identifies and extracts string literals
from Python source code. It handles all string types: regular, f-strings, raw strings,
byte strings, and combinations.

Reference: ADR-018 - E501 String Literal Fixer Architecture
"""

import re
from typing import List

from .errors import ParseError
from .models import StringLiteral


class StringLiteralParser:
    """Parse and extract string literals from Python source code.

    This parser uses regex-based pattern matching to identify string literals
    in source lines and extract their metadata (prefix, quotes, content).

    It handles:
    - Regular strings: "..." or '...'
    - F-strings: f"..." with interpolations
    - Raw strings: r"..."
    - Byte strings: b"..."
    - Combined prefixes: rf"...", br"...", etc.
    - Escaped quotes: "He said \"hello\""
    - Triple-quoted strings: \"\"\"...\"\"\" or '''...'''
    """

    # Regex to match string literals with prefixes
    # Handles both single/double quotes and triple-quoted strings
    # Group 1: prefix (f, r, b, rf, br, etc.) - can be empty
    # Group 2: quote style (""", ''', ", or ')
    # Group 3: string content (uses non-greedy match with proper escape handling)
    STRING_PATTERN = re.compile(
        r"([fFrRbB]*)"  # prefix
        r'("""|\'\'\''  # opening quote (triple or single)
        r'|["\'])'
        # content (handles escapes and doesn't match closing quote)
        r"((?:\\.|(?!\2).)*?)"
        r"\2",  # closing quote (backreference to group 2)
        re.MULTILINE | re.DOTALL,
    )

    def __init__(self) -> None:
        """Initialize the StringLiteralParser."""
        self.string_pattern = self.STRING_PATTERN

    def parse_line(self, line: str, line_number: int = 1) -> List[StringLiteral]:
        """Extract all string literals from a line.

        This method finds all string literals in a source line and returns
        their metadata. Multiple strings on one line are all extracted.

        Args:
            line: Source code line to parse
            line_number: Line number for error reporting (1-indexed)

        Returns:
            List of StringLiteral objects found in the line.
            Returns empty list if no strings found.

        Raises:
            ParseError: If parsing encounters an unexpected error
        """
        literals: List[StringLiteral] = []

        try:
            # Skip lines that are comments (# before any string)
            comment_pos = line.find("#")
            search_end = comment_pos if comment_pos >= 0 else len(line)

            # Find all string literals in the non-comment part
            for match in self.string_pattern.finditer(line[:search_end]):
                prefix = match.group(1)
                quote_char = match.group(2)
                content = match.group(3)

                literal = StringLiteral(
                    prefix=prefix,
                    quote_char=quote_char,
                    content=content,
                    line_number=line_number,
                    col_start=match.start(),
                    col_end=match.end(),
                )

                literals.append(literal)

            return literals

        except Exception as e:
            raise ParseError(f"Failed to parse line {line_number}: {str(e)}") from e

    def is_safe_to_transform(self, literal: StringLiteral) -> bool:
        """Check if a string literal is safe to wrap.

        Conservative approach: only wrap strings that we're confident about.

        Strings that are SAFE to wrap:
        - Regular strings: "..." or '...'
        - Raw strings: r"..." (safe - backslashes are literal)
        - Byte strings: b"..."

        Strings that are UNSAFE to wrap (skipped):
        - F-strings: f"..." (interpolations {expr} make splitting risky)
        - Triple-quoted strings (multiline - different wrapping strategy needed)

        Args:
            literal: StringLiteral to check

        Returns:
            True if safe to wrap, False if should be skipped
        """
        # Skip f-strings - interpolations make safe splitting complex
        if literal.is_fstring:
            return False

        # Skip triple-quoted strings (would need special multiline handling)
        if literal.is_triple_quoted:
            return False

        # All other strings are safe: regular, raw, byte
        return True

    def _is_triple_quoted(self, literal: StringLiteral) -> bool:
        """Check if a string literal uses triple quotes.

        Note: This requires checking the original source line since
        the StringLiteral object only stores the quote character.

        Args:
            literal: StringLiteral to check

        Returns:
            True if the literal uses triple quotes (tripled quotes)
        """
        # For Phase 1, we'll add detection after full parser is done
        # This is a placeholder that returns False for now
        return False

    def parse_file(self, content: str) -> List[tuple[int, StringLiteral]]:
        """Parse all string literals in a multi-line string.

        Args:
            content: Full file content

        Returns:
            List of (line_number, StringLiteral) tuples
        """
        results: List[tuple[int, StringLiteral]] = []

        for line_num, line in enumerate(content.splitlines(), 1):
            literals = self.parse_line(line, line_num)
            for literal in literals:
                results.append((line_num, literal))

        return results
