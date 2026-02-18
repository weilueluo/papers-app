"""Tests for CLI commands (offline, no network)."""
import tempfile
from pathlib import Path
from unittest.mock import patch

from click.testing import CliRunner

from bib.cli import cli
from bib.models import Paper


def _setup_base(d: str) -> Path:
    base = Path(d)
    (base / "master.bib").write_text("", encoding="utf-8")
    (base / "notes").mkdir(exist_ok=True)
    (base / "cache").mkdir(exist_ok=True)
    return base


def test_add_bibtex():
    runner = CliRunner()
    with tempfile.TemporaryDirectory() as d:
        base = _setup_base(d)
        bib = '@article{test2023, title={Test Paper}, author={Smith, Alice}, year={2023}}'
        with runner.isolated_filesystem(temp_dir=base):
            import os
            os.chdir(base)
            result = runner.invoke(cli, ["add", "--bibtex", bib, "--no-cache"])
            assert result.exit_code == 0, result.output
            assert "Test Paper" in result.output


def test_list_empty():
    runner = CliRunner()
    with tempfile.TemporaryDirectory() as d:
        base = _setup_base(d)
        with runner.isolated_filesystem(temp_dir=base):
            import os
            os.chdir(base)
            result = runner.invoke(cli, ["list"])
            assert result.exit_code == 0
            assert "No papers" in result.output


def test_export_empty():
    runner = CliRunner()
    with tempfile.TemporaryDirectory() as d:
        base = _setup_base(d)
        with runner.isolated_filesystem(temp_dir=base):
            import os
            os.chdir(base)
            result = runner.invoke(cli, ["export", "--format", "md"])
            assert result.exit_code == 0
