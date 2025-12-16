"""
File processor for E501 string literal fixer.

This module provides FileProcessor - the main orchestrator that coordinates
parsing, wrapping, and file I/O operations.

Reference: ADR-018 - E501 String Literal Fixer Architecture
"""

from pathlib import Path
from typing import Optional

from .algorithms import BreakPointFinder, StringWrapper
from .errors import FileProcessingError
from .models import DirectoryResult, ProcessResult
from .parser import StringLiteralParser


class FileProcessor:
    """Orchestrate parsing, wrapping, and file I/O.

    This class coordinates the entire E501 fixing workflow:
    1. Parse file to extract string literals
    2. Find break points for long strings
    3. Apply wrapping transformations
    4. Write fixed code back to file
    """

    def __init__(
        self,
        max_line_length: int = 88,
        default_indentation: str = "    ",
    ) -> None:
        """Initialize FileProcessor.

        Args:
            max_line_length: Maximum allowed line length (default: 88)
            default_indentation: Indentation string for wrapped lines
        """
        self.max_line_length = max_line_length
        self.default_indentation = default_indentation
        self.parser = StringLiteralParser()
        self.break_finder = BreakPointFinder()
        self.wrapper = StringWrapper()

    def process_file(self, filepath: Path) -> ProcessResult:
        """Process single file for E501 violations.

        Reads file, identifies long string literals, applies wrapping
        transformations, and writes results back to file.

        Args:
            filepath: Path to Python file to process

        Returns:
            ProcessResult with metrics about the processing
        """
        result = ProcessResult(str(filepath))

        try:
            # Read file
            content = filepath.read_text(encoding="utf-8")
            result.lines_processed = len(content.splitlines())

            # Parse and process lines
            lines = content.splitlines(keepends=True)
            modified_lines = []

            for line_num, line in enumerate(lines, 1):
                # Parse strings in this line
                literals = self.parser.parse_line(line.rstrip("\n\r"), line_num)

                # Check each literal for wrapping opportunity
                if not literals or not self.parser.is_safe_to_transform(literals[0]):
                    modified_lines.append(line)
                    continue

                # For now, just pass through (Phase 3 placeholder)
                # Phase 3+ will implement actual wrapping
                modified_lines.append(line)

            # Write back to file
            new_content = "".join(modified_lines)
            filepath.write_text(new_content, encoding="utf-8")

        except Exception as e:
            raise FileProcessingError(f"Error processing {filepath}: {str(e)}") from e

        return result

    def process_directory(
        self,
        root: Path,
        exclude_patterns: Optional[list[str]] = None,
    ) -> DirectoryResult:
        """Process directory recursively.

        Finds all Python files in directory tree, processes each,
        and aggregates results.

        Args:
            root: Root directory to process
            exclude_patterns: Patterns to exclude (e.g., ".gitban/")

        Returns:
            DirectoryResult with aggregated metrics
        """
        result = DirectoryResult(str(root))

        if exclude_patterns is None:
            exclude_patterns = [".gitban/", "__pycache__/", ".venv/"]

        # Find all Python files
        py_files = root.glob("**/*.py")

        # Filter by exclude patterns
        for py_file in py_files:
            # Check if file matches any exclude pattern
            relative = py_file.relative_to(root)
            if any(pattern in str(relative) for pattern in exclude_patterns):
                continue

            # Process file
            try:
                file_result = self.process_file(py_file)
                result.add_file_result(file_result)
            except Exception as e:
                # Track error but continue processing
                file_result = ProcessResult(str(py_file))
                file_result.errors.append(str(e))
                result.add_file_result(file_result)

        return result
