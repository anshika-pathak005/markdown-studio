"""Unit tests for validators and file helpers."""

import pytest
from pathlib import Path
from app.utils.validators import (
    validate_filename,
    validate_foldername,
    sanitize_filename,
    is_markdown_file,
    ensure_md_extension,
)
from app.utils.file_helpers import (
    atomic_write,
    safe_read,
    count_words,
    count_chars,
    estimate_reading_time,
)


def test_validate_filename_valid():
    valid, msg = validate_filename("My Notes.md")
    assert valid is True
    assert msg == ""


def test_validate_filename_invalid_chars():
    for char in ['<', '>', ':', '"', '/', '\\', '|', '?', '*']:
        valid, msg = validate_filename(f"Note{char}Test.md")
        assert valid is False
        assert "illegal" in msg or "character" in msg


def test_validate_filename_reserved():
    for name in ["CON.md", "prn.md", "AUX.md", "NUL.md", "COM1.md"]:
        valid, msg = validate_filename(name)
        assert valid is False
        assert "reserved" in msg


def test_validate_foldername():
    valid, _ = validate_foldername("Project Notes")
    assert valid is True

    valid, _ = validate_foldername("Notes:Sub")
    assert valid is False


def test_sanitize_filename():
    sanitized = sanitize_filename("Bad:Name?*.md")
    assert ":" not in sanitized
    assert "?" not in sanitized
    assert "*" not in sanitized


def test_is_markdown_file():
    assert is_markdown_file(Path("doc.md")) is True
    assert is_markdown_file(Path("doc.markdown")) is True
    assert is_markdown_file(Path("image.png")) is False


def test_ensure_md_extension():
    assert ensure_md_extension("test") == "test.md"
    assert ensure_md_extension("test.md") == "test.md"


def test_atomic_write_and_safe_read(tmp_path):
    target = tmp_path / "test.md"
    content = "# Hello Markdown Studio\nThis is a test."
    success = atomic_write(target, content)
    assert success is True
    assert target.exists()

    read_back = safe_read(target)
    assert read_back == content


def test_count_words_and_reading_time():
    text = "One two three four five"
    assert count_words(text) == 5
    assert count_chars(text) == len(text)
    assert "min read" in estimate_reading_time(text)
