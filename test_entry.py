"""Local tests for the Self-Incriminating Bug Lines entry.

Run: python3 -m pytest test_entry.py -v
(or: python3 test_entry.py, which runs pytest if available, else unittest)
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
MAIN = HERE / "main.py"

EXPECTED = "Calendar deleted my birthday \u2014 I told it I was born yesterday"


def run_entry(tmp_path):
    """Run main.py with output redirected to a temp dir; return (proc, file)."""
    out = tmp_path / "entry.txt"
    env = dict(os.environ, MAKEFUN_OUTPUT=str(out))
    proc = subprocess.run(
        [sys.executable, str(MAIN)],
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    return proc, out


def test_exit_code_zero(tmp_path):
    proc, _ = run_entry(tmp_path)
    assert proc.returncode == 0, proc.stderr


def test_entry_file_exists(tmp_path):
    _, out = run_entry(tmp_path)
    assert out.is_file()


def test_exact_content(tmp_path):
    _, out = run_entry(tmp_path)
    assert out.read_text(encoding="utf-8") == EXPECTED


def test_length_within_gate(tmp_path):
    _, out = run_entry(tmp_path)
    text = out.read_text(encoding="utf-8")
    assert 1 <= len(text) <= 200


def test_not_only_whitespace(tmp_path):
    _, out = run_entry(tmp_path)
    assert out.read_text(encoding="utf-8").strip() != ""


def test_single_line(tmp_path):
    _, out = run_entry(tmp_path)
    text = out.read_text(encoding="utf-8")
    assert "\n" not in text and "\r" not in text


def test_valid_utf8_no_bom(tmp_path):
    _, out = run_entry(tmp_path)
    raw = out.read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf")
    raw.decode("utf-8")


def test_no_trailing_junk(tmp_path):
    _, out = run_entry(tmp_path)
    text = out.read_text(encoding="utf-8")
    assert text == text.strip()
    assert not text.endswith("\n")


def test_deterministic_two_runs(tmp_path):
    _, out1 = run_entry(tmp_path / "a")
    _, out2 = run_entry(tmp_path / "b")
    assert out1.read_bytes() == out2.read_bytes()


def test_stdout_prints_the_line(tmp_path):
    proc, _ = run_entry(tmp_path)
    assert proc.stdout.strip() == EXPECTED


def test_no_stderr_on_success(tmp_path):
    proc, _ = run_entry(tmp_path)
    assert proc.stderr == ""


def test_line_is_self_incriminating(tmp_path):
    _, out = run_entry(tmp_path)
    text = out.read_text(encoding="utf-8")
    assert "I told it I was born yesterday" in text


def test_line_is_short_one_breath(tmp_path):
    _, out = run_entry(tmp_path)
    assert len(out.read_text(encoding="utf-8")) <= 130


def test_main_imports_cleanly():
    proc = subprocess.run(
        [sys.executable, "-c", "import sys; sys.path.insert(0, '.'); import main"],
        cwd=str(HERE),
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert proc.returncode == 0, proc.stderr


def test_second_run_overwrites_idempotently(tmp_path):
    _, out = run_entry(tmp_path)
    first = out.read_bytes()
    proc, _ = run_entry(tmp_path)
    assert proc.returncode == 0
    assert out.read_bytes() == first


def test_output_dir_created_when_missing(tmp_path):
    nested = tmp_path / "deep" / "deeper" / "entry.txt"
    env = dict(os.environ, MAKEFUN_OUTPUT=str(nested))
    proc = subprocess.run(
        [sys.executable, str(MAIN)],
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert proc.returncode == 0, proc.stderr
    assert nested.read_text(encoding="utf-8") == EXPECTED


def test_validate_rejects_bad_lines():
    sys.path.insert(0, str(HERE))
    import main

    with pytest.raises(ValueError):
        main.validate("")
    with pytest.raises(ValueError):
        main.validate("   ")
    with pytest.raises(ValueError):
        main.validate("x" * 201)
    with pytest.raises(ValueError):
        main.validate("two\nlines")
