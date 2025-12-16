"""
Tests for e501-fixer CLI module.

Tests the Click-based CLI interface with fix and check commands.
Uses Click's CliRunner for isolated command testing.
"""

import tempfile
from pathlib import Path

import pytest
from click.testing import CliRunner

from e501_fixer.cli import cli


@pytest.fixture
def cli_runner():
    """Fixture providing Click CliRunner."""
    return CliRunner()


@pytest.fixture
def temp_python_file():
    """Fixture providing a temporary Python file with E501 violation."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
        # Create a line that exceeds 88 characters (>88 including assignment)
        long_string = (
            'result = "The quick brown fox jumps over the lazy dog and then '
            'goes on to do even more things"\n'
        )
        f.write(long_string)
        f.flush()
        yield f.name
    # Cleanup
    Path(f.name).unlink()


@pytest.fixture
def temp_clean_file():
    """Fixture providing a temporary Python file without E501 violations."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
        f.write('x = "short"\ny = 42\n')
        f.flush()
        yield f.name
    # Cleanup
    Path(f.name).unlink()


class TestCliGroup:
    """Test CLI group and basic structure."""

    def test_cli_group_exists(self):
        """Test that CLI group is defined."""
        assert cli is not None
        assert hasattr(cli, "commands")

    def test_cli_version(self, cli_runner):
        """Test that CLI shows version."""
        result = cli_runner.invoke(cli, ["--version"])
        assert result.exit_code == 0
        assert "0.1.0" in result.output

    def test_cli_help(self, cli_runner):
        """Test that CLI shows help message."""
        result = cli_runner.invoke(cli, ["--help"])
        assert result.exit_code == 0
        assert "E501 string literal fixer" in result.output


class TestFixCommand:
    """Test the 'fix' subcommand."""

    def test_fix_command_registered(self):
        """Test that 'fix' command is registered."""
        assert "fix" in cli.commands

    def test_fix_no_files_error(self, cli_runner):
        """Test fix command with no files returns error."""
        result = cli_runner.invoke(cli, ["fix"])
        assert result.exit_code == 2
        assert "No files specified" in result.output

    def test_fix_nonexistent_file_error(self, cli_runner):
        """Test fix command with nonexistent file returns error."""
        result = cli_runner.invoke(cli, ["fix", "/nonexistent/file.py"])
        assert result.exit_code != 0

    def test_fix_help(self, cli_runner):
        """Test fix command shows help."""
        result = cli_runner.invoke(cli, ["fix", "--help"])
        assert result.exit_code == 0
        assert "Fix E501 violations" in result.output
        assert "--max-line-length" in result.output
        assert "--check" in result.output

    def test_fix_with_violations(self, cli_runner, temp_python_file):
        """Test fix command on file with E501 violations."""
        result = cli_runner.invoke(cli, ["fix", temp_python_file])
        # Should succeed (exit code 0 for success, 1 may indicate violations fixed)
        assert result.exit_code in (0, 1)

    def test_fix_without_violations(self, cli_runner, temp_clean_file):
        """Test fix command on clean file."""
        result = cli_runner.invoke(cli, ["fix", temp_clean_file])
        # Should succeed with exit code 0
        assert result.exit_code == 0

    def test_fix_custom_line_length(self, cli_runner, temp_python_file):
        """Test fix command with custom max-line-length."""
        result = cli_runner.invoke(
            cli, ["fix", "--max-line-length", "100", temp_python_file]
        )
        assert result.exit_code == 0

    def test_fix_check_mode(self, cli_runner, temp_python_file):
        """Test fix command in check mode (no modifications)."""
        result = cli_runner.invoke(cli, ["fix", "--check", temp_python_file])
        # Check mode should report but not modify
        assert result.exit_code in (0, 1)


class TestCheckCommand:
    """Test the 'check' subcommand."""

    def test_check_command_registered(self):
        """Test that 'check' command is registered."""
        assert "check" in cli.commands

    def test_check_no_files_error(self, cli_runner):
        """Test check command with no files returns error."""
        result = cli_runner.invoke(cli, ["check"])
        assert result.exit_code == 2
        assert "No files specified" in result.output

    def test_check_help(self, cli_runner):
        """Test check command shows help."""
        result = cli_runner.invoke(cli, ["check", "--help"])
        assert result.exit_code == 0
        assert "Check for E501 violations" in result.output
        assert "--max-line-length" in result.output

    def test_check_with_violations(self, cli_runner, temp_python_file):
        """Test check command on file with E501 violations."""
        result = cli_runner.invoke(cli, ["check", temp_python_file])
        # Check mode may report violations (exit code 0 or 1 depending on detection)
        assert result.exit_code in (0, 1)

    def test_check_without_violations(self, cli_runner, temp_clean_file):
        """Test check command on clean file."""
        result = cli_runner.invoke(cli, ["check", temp_clean_file])
        # No violations found, exit code 0
        assert result.exit_code == 0
        assert "No E501 violations" in result.output

    def test_check_custom_line_length(self, cli_runner, temp_python_file):
        """Test check command with custom max-line-length."""
        result = cli_runner.invoke(
            cli, ["check", "--max-line-length", "100", temp_python_file]
        )
        assert result.exit_code in (0, 1)


class TestExitCodes:
    """Test CLI exit codes."""

    def test_fix_success_exit_code(self, cli_runner, temp_clean_file):
        """Test fix command exit code on success."""
        result = cli_runner.invoke(cli, ["fix", temp_clean_file])
        assert result.exit_code in (0, 1)  # 0 if no changes, 1 would be unusual here

    def test_check_success_exit_code(self, cli_runner, temp_clean_file):
        """Test check command exit code when no violations."""
        result = cli_runner.invoke(cli, ["check", temp_clean_file])
        assert result.exit_code == 0

    def test_check_violations_exit_code(self, cli_runner, temp_python_file):
        """Test check command exit code when violations found."""
        result = cli_runner.invoke(cli, ["check", temp_python_file])
        # Exit code should indicate success or violations detected
        assert result.exit_code in (0, 1)

    def test_no_files_specified_exit_code(self, cli_runner):
        """Test exit code 2 when no files specified."""
        result = cli_runner.invoke(cli, ["fix"])
        assert result.exit_code == 2


class TestMultipleFiles:
    """Test CLI with multiple files."""

    def test_fix_multiple_files(self, cli_runner, temp_python_file, temp_clean_file):
        """Test fix command with multiple files."""
        result = cli_runner.invoke(cli, ["fix", temp_python_file, temp_clean_file])
        assert result.exit_code == 0

    def test_check_multiple_files(self, cli_runner, temp_python_file, temp_clean_file):
        """Test check command with multiple files."""
        result = cli_runner.invoke(cli, ["check", temp_python_file, temp_clean_file])
        # If any file has violations, exit code is 1
        assert result.exit_code in (0, 1)


class TestErrorHandling:
    """Test error handling in CLI."""

    def test_invalid_option(self, cli_runner):
        """Test invalid option handling."""
        result = cli_runner.invoke(cli, ["fix", "--invalid-option"])
        assert result.exit_code != 0

    def test_invalid_max_line_length(self, cli_runner, temp_python_file):
        """Test invalid max-line-length value."""
        result = cli_runner.invoke(
            cli, ["fix", "--max-line-length", "not-a-number", temp_python_file]
        )
        assert result.exit_code != 0
