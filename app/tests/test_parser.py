"""
tests/test_parser.py
Tests del parser LL(1) completo (stack machine + validator).
"""
import pytest
from app.parser.validators import validate_path

VALID_PATHS = [
    r"C:\Users\mateo\archivo.txt",
    r"D:\Docs\tesis.pdf",
    r"E:\Music\song.mp3",
    r"A:\Proyecto-1\Docs.v2\main.py",
    r"C:\file.txt",
    r"M:\a1\readme.md",
    r"H:\carpeta\sub-dir\doc_2025.txt",
    r"B:\folder\file.py",
]

INVALID_PATHS = [
    r"Z:\archivo.txt",
    r"I:\archivo.txt",
    r"N:\folder\file.txt",
    r"C:\\bad",
    r"C:\--folder\file.txt",
    r"C:\..bad\file.txt",
    r"C:\a\file.txt",
    r"C:\folder.\file.txt",
    r"C:\folder-\file.txt",
    r"C:\my_folder\file.txt",
    r"C:\folder\bad__file.txt",
    r"C:\folder\_bad.txt",
    r"C:\folder\bad_.txt",
    r"C:\folder\my-file.txt",
    r"C:\folder\file.toolong",
]


@pytest.mark.parametrize("path", VALID_PATHS)
def test_valid_paths_accepted(path):
    result = validate_path(path)
    assert result.is_valid, (
        f"Se esperaba VÁLIDA pero fue INVÁLIDA: {path}\n"
        f"Lex: {result.lex_error}\nParse: {result.parse_error}"
    )


@pytest.mark.parametrize("path", INVALID_PATHS)
def test_invalid_paths_rejected(path):
    result = validate_path(path)
    assert not result.is_valid, (
        f"Se esperaba INVÁLIDA pero fue VÁLIDA: {path}"
    )


def test_valid_path_has_tokens():
    result = validate_path(r"C:\Users\file.txt")
    assert len(result.tokens) > 0


def test_valid_path_has_parse_result():
    result = validate_path(r"C:\Users\file.txt")
    assert result.parse_result is not None
    assert result.parse_result.accepted


def test_valid_path_has_applied_productions():
    result = validate_path(r"C:\Users\file.txt")
    assert len(result.parse_result.applied_productions) > 0


def test_valid_path_has_leftmost_derivation():
    result = validate_path(r"C:\Users\file.txt")
    assert len(result.leftmost_derivation) > 0


def test_valid_path_has_syntax_tree():
    result = validate_path(r"C:\Users\file.txt")
    assert result.syntax_tree is not None
    assert result.syntax_tree.root is not None


def test_invalid_path_has_error_message():
    result = validate_path(r"Z:\file.txt")
    assert result.lex_error or result.parse_error


def test_parser_steps_table():
    result = validate_path(r"C:\file.txt")
    assert result.parse_result is not None
    assert len(result.parse_result.steps) > 0


def test_stack_steps_have_actions():
    result = validate_path(r"C:\file.txt")
    actions = [s.action for s in result.parse_result.steps]
    has_expand = any("Expandir" in a for a in actions)
    has_match = any("Match" in a for a in actions)
    has_accept = any("Aceptar" in a for a in actions)
    assert has_expand and has_match and has_accept
