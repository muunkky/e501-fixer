"""
Command-line interface for e501-fixer.

This module provides the CLI entry point for the e501-fixer tool, enabling
command-line usage for fixing E501 violations in Python source files.
"""

from pathlib import Path

try:
    import click
except ImportError:
    raise ImportError(
        "The 'click' package is required for CLI usage. "
        "Install it with: pip install e501-fixer[cli]"
    )

from e501_fixer import __version__
from e501_fixer.processor import FileProcessor


@click.group()
@click.version_option(version=__version__)
def cli() -> None:
    """E501 string literal fixer - automatic wrapping for PEP 8 compliance.

    Fix E501 (line too long) violations in Python files by automatically
    wrapping string literals using implicit string concatenation.
    """
    pass


@cli.command()
@click.argument("files", nargs=-1, type=click.Path(exists=True))
@click.option(
    "--max-line-length",
    default=88,
    type=int,
    help="Maximum line length (default: 88)",
)
@click.option(
    "--check",
    is_flag=True,
    help="Check mode: report violations without fixing",
)
def fix(files: tuple[str, ...], max_line_length: int, check: bool) -> None:
    """Fix E501 violations by wrapping long strings.

    Wraps long string literals using Python's implicit string concatenation
    to comply with PEP 8 line length limits.

    FILES: Python files or directories to process
    """
    if not files:
        click.echo("Error: No files specified", err=True)
        raise SystemExit(2)

    processor = FileProcessor(max_line_length=max_line_length)

    total_violations = 0
    total_fixes = 0

    for file_path_str in files:
        file_path = Path(file_path_str)

        if file_path.is_file():
            # Process single file
            file_result = processor.process_file(file_path)
            total_violations += file_result.violations_found
            total_fixes += file_result.fixes_applied

            if check:
                if file_result.violations_found > 0:
                    msg = (
                        f"{file_path}: "
                        f"{file_result.violations_found} E501 violations found"
                    )
                    click.echo(msg)
            else:
                if file_result.fixes_applied > 0:
                    msg = f"{file_path}: Fixed {file_result.fixes_applied} violations"
                    click.echo(msg)

        elif file_path.is_dir():
            # Process directory
            dir_result = processor.process_directory(file_path)
            total_violations += dir_result.total_violations
            total_fixes += dir_result.total_fixes

            if check:
                msg = (
                    f"{file_path}: {dir_result.total_violations} violations in "
                    f"{dir_result.files_processed} files"
                )
                click.echo(msg)
            else:
                msg = (
                    f"{file_path}: Fixed {dir_result.total_fixes} violations in "
                    f"{dir_result.files_processed} files"
                )
                click.echo(msg)

    # Exit with appropriate code
    if check and total_violations > 0:
        raise SystemExit(1)  # Violations found
    elif not check and total_fixes > 0:
        raise SystemExit(0)  # Fixes applied successfully
    else:
        raise SystemExit(0)  # No violations or fixes


@cli.command()
@click.argument("files", nargs=-1, type=click.Path(exists=True))
@click.option(
    "--max-line-length",
    default=88,
    type=int,
    help="Maximum line length (default: 88)",
)
def check(files: tuple[str, ...], max_line_length: int) -> None:
    """Check for E501 violations without fixing.

    Reports E501 violations without modifying files. Useful for CI/CD pipelines.

    FILES: Python files or directories to check
    """
    if not files:
        click.echo("Error: No files specified", err=True)
        raise SystemExit(2)

    processor = FileProcessor(max_line_length=max_line_length)

    total_violations = 0

    for file_path_str in files:
        file_path = Path(file_path_str)

        if file_path.is_file():
            file_result = processor.process_file(file_path)
            total_violations += file_result.violations_found

            if file_result.violations_found > 0:
                click.echo(
                    f"{file_path}: {file_result.violations_found} E501 violations found"
                )

        elif file_path.is_dir():
            dir_result = processor.process_directory(file_path)
            total_violations += dir_result.total_violations

            if dir_result.total_violations > 0:
                msg = (
                    f"{file_path}: {dir_result.total_violations} violations in "
                    f"{dir_result.files_processed} files"
                )
                click.echo(msg)

    if total_violations > 0:
        click.echo(f"\nTotal: {total_violations} E501 violations found")
        raise SystemExit(1)
    else:
        click.echo("No E501 violations found")
        raise SystemExit(0)


if __name__ == "__main__":
    cli()
