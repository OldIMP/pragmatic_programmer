"""Tests for the Exercise 12 scanner and Exercise 13 rewriter."""

import shutil
from pathlib import Path

from exercise_12_13_camel_to_snake import ENCODING, Occurrence, camel_to_snake


def _files_by_path(root: Path) -> dict[Path, bytes]:
    return {
        path.relative_to(root): path.read_bytes()
        for path in root.rglob("*")
        if path.is_file()
    }


def test_rewrite_matches_expected_tree_and_backup(tmp_path: Path) -> None:
    """The rewritten tree matches every provided expected file at the same path.
    Only rewritten files are backed up with their original contents.
    """
    fixtures = Path(__file__).with_name("test_data")
    source = fixtures / "source"
    shutil.copytree(source, tmp_path, dirs_exist_ok=True)

    camel_to_snake(tmp_path, write=True)

    backup = "backup"
    actual_rewritten = {
        p: b for p, b in _files_by_path(tmp_path).items() if p.parts[0] != backup
    }
    expected_rewritten = _files_by_path(fixtures / "expected")
    assert actual_rewritten == expected_rewritten

    expected_backup = {
        p: b for p, b in _files_by_path(source).items() if b != expected_rewritten[p]
    }
    assert _files_by_path(tmp_path / backup) == expected_backup


def test_report_does_not_write(tmp_path: Path) -> None:
    """Report original locations of real matches without changing any files."""
    filename = "main.js"
    source = tmp_path / filename
    code = b'// ignoreThis\r\nconst fetchHTTP2Data = "keepThis";\r\nfetchHTTP2Data;\r\n'
    source.write_bytes(code)
    (tmp_path / "notes.txt").write_text("ignoreThis", encoding=ENCODING)

    assert camel_to_snake(tmp_path) == [
        Occurrence(source, 2, "fetchHTTP2Data"),
        Occurrence(source, 3, "fetchHTTP2Data"),
    ]
    assert source.read_bytes() == code

    backup = tmp_path / "backup"
    assert not (backup).exists()

    camel_to_snake(tmp_path, write=True)

    assert source.read_bytes() == code.replace(b"fetchHTTP2Data", b"fetch_http2_data")
    assert (backup / filename).read_bytes() == code


def test_python_rewrite_preserves_string_data(tmp_path: Path) -> None:
    """Update docstring references but not identical text in multiline data."""
    source = tmp_path / "main.py"
    source.write_text(
        "def myMethod():\n"
        '    r"""This function is `myMethod`."""\n'
        '    return """This is just some string: `myMethod`."""\n',
        encoding=ENCODING,
        newline="\n",
    )

    camel_to_snake(tmp_path, write=True)

    assert source.read_text(encoding=ENCODING) == (
        "def my_method():\n"
        '    r"""This function is `my_method`."""\n'
        '    return """This is just some string: `myMethod`."""\n'
    )
