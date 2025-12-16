"""
Custom exceptions for E501 string literal fixer.

Reference: ADR-018 - E501 String Literal Fixer Architecture
"""


class E501FixerError(Exception):
    """Base exception for all E501 fixer errors.

    All exceptions raised by the E501 fixer inherit from this class,
    allowing callers to catch all fixer-specific errors.
    """

    pass


class ParseError(E501FixerError):
    """Raised when parsing a string literal fails.

    This typically occurs when the regex pattern doesn't match expected
    format, or when string metadata extraction encounters an error.
    """

    pass


class TransformError(E501FixerError):
    """Raised when transformation is unsafe or cannot be completed.

    This is raised when:
    - The string cannot be safely wrapped (e.g., f-strings)
    - The transformation would violate safety constraints
    - Breaking/wrapping logic encounters an error
    """

    pass


class FileProcessingError(E501FixerError):
    """Raised when file I/O operations fail.

    This includes:
    - File not found
    - Permission denied
    - Encoding errors
    - Write failures
    """

    pass
