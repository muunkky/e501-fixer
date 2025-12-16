"""
String wrapping algorithms for E501 fixer.

This module provides BreakPointFinder and StringWrapper classes for
identifying optimal break points and applying wrapping transformations
to string literals.

Reference: ADR-018 - E501 String Literal Fixer Architecture
"""

from typing import Optional

from .models import StringLiteral


class BreakPointFinder:
    """Find optimal break points in string content.

    This class identifies where a string literal can be safely split to
    comply with line length limits. It finds the last space before the
    target break point to maximize content on each line.
    """

    def find_break_point(
        self,
        content: str,
        max_line_length: int,
        current_line_prefix_len: int,
    ) -> Optional[int]:
        """Find the last space before line limit.

        Given the current line prefix (code before the string) and the
        maximum line length, finds the best position to break the string.
        The break point is the position of the last space that allows
        the first part to fit within the limit.

        Args:
            content: String content (without quotes or prefix)
            max_line_length: Maximum allowed line length (usually 88)
            current_line_prefix_len: Length of code before string starts
                (e.g., "x = \"" = 5 characters before content starts)

        Returns:
            Index where to split (position after the space), or None
            if no good break point found.
        """
        # Calculate how much space we have for content on this line
        # We need to account for:
        # - The current prefix (code before string)
        # - Opening quote(s)
        # - Closing quote(s)
        available_space = max_line_length - current_line_prefix_len

        # If content already fits, no break needed
        if len(content) <= available_space:
            return None

        # Find the last space before the available space
        # We look for spaces in content[0:available_space]
        search_region = content[:available_space]
        last_space_index = search_region.rfind(" ")

        # If no space found, string is not breakable
        if last_space_index == -1:
            return None

        # If the space is at the very beginning, it's not a meaningful split
        if last_space_index == 0:
            return None

        # Return position AFTER the space (start of next part)
        return last_space_index + 1

    def is_breakable(self, content: str) -> bool:
        """Check if string has breakable points (spaces).

        A string is breakable if it contains at least one space that
        could potentially be used as a break point.

        Args:
            content: String content to check

        Returns:
            True if string has at least one space, False otherwise
        """
        return " " in content


class StringWrapper:
    """Apply wrapping transformation to string literals.

    This class takes a string literal and a break point, then produces
    a wrapped version using implicit string concatenation.
    """

    def wrap(
        self,
        literal: StringLiteral,
        break_point: int,
        indentation: str = "    ",
    ) -> Optional[str]:
        """Wrap a string literal into multiple parts.

        Splits a string literal at the break point and formats it as
        implicit concatenation using parentheses:

            (
                "part1 "
                "part2"
            )

        Args:
            literal: StringLiteral to wrap
            break_point: Index in content where to split
            indentation: Indentation string for wrapped parts (default: 4 spaces)

        Returns:
            Wrapped string using implicit concatenation, or None if
            wrapping is unsafe or break point is invalid.
        """
        # Validate break point
        if break_point <= 0 or break_point > len(literal.content):
            return None

        # Split content at break point
        left_part = literal.content[:break_point]
        right_part = literal.content[break_point:]

        # Build the wrapped version using implicit string concatenation
        quote = literal.quote_char
        left_line = f"{indentation}{quote}{left_part}{quote}"
        right_line = f"{indentation}{quote}{right_part}{quote}"
        wrapped = f"(\n{left_line}\n{right_line}\n)"

        return wrapped

    def preserve_semantics(self, original: str, wrapped: str) -> bool:
        """Verify that wrapping preserved string semantics.

        This is a conservative check: we can't fully verify that the
        wrapped version is semantically identical without actually
        evaluating both, but we can check basic properties.

        Args:
            original: Original string literal (with quotes and prefix)
            wrapped: Wrapped version (with parentheses and newlines)

        Returns:
            True if wrapping appears to preserve semantics
        """
        # For Phase 1, just verify both are non-empty
        # More comprehensive checking in Phase 2
        return bool(original) and bool(wrapped)
