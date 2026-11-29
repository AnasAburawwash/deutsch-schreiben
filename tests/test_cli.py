"""Smoke tests: the package imports and the ``ds`` command answers."""

import subprocess
import sys

import pytest

import deutsch_schreiben
from deutsch_schreiben import cli


def test_version_is_set() -> None:
    assert deutsch_schreiben.__version__


def test_version_flag(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc:
        cli.main(["--version"])
    assert exc.value.code == 0
    assert capsys.readouterr().out.strip() == f"ds {deutsch_schreiben.__version__}"


def test_module_runs_without_arguments() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "deutsch_schreiben.cli"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert "usage: ds" in result.stdout
