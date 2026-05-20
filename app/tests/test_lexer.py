"""
tests/test_lexer.py
Tests unitarios para el tokenizador léxico.
"""
import pytest
from app.parser.lexer import tokenize, Token, LexerError
from app.parser.grammar import (
    DRIVE_TOKEN, BACKSLASH_TOKEN, FOLDER_TOKEN,
    FILENAME_TOKEN, DOT_TOKEN, EXT_TOKEN, EOF_TOKEN,
)


def token_kinds(path: str):
    """Helper: retorna solo los tipos de tokens."""
    return [t.kind for t in tokenize(path)]


# ─── Casos válidos ────────────────────────────────────────────────────────────

def test_simple_path():
    kinds = token_kinds(r"C:\Users\file.txt")
    assert kinds[0] == DRIVE_TOKEN
    assert BACKSLASH_TOKEN in kinds
    assert FOLDER_TOKEN in kinds
    assert FILENAME_TOKEN in kinds
    assert DOT_TOKEN in kinds
    assert EXT_TOKEN in kinds
    assert kinds[-1] == EOF_TOKEN


def test_drive_value():
    tokens = tokenize(r"C:\file.txt")
    assert tokens[0].kind == DRIVE_TOKEN
    assert tokens[0].value == "C:"


def test_multi_folder_path():
    kinds = token_kinds(r"D:\Docs\Sub\file.pdf")
    folder_count = kinds.count(FOLDER_TOKEN)
    assert folder_count == 2


def test_file_without_folders():
    kinds = token_kinds(r"A:\readme.md")
    assert FOLDER_TOKEN not in kinds
    assert FILENAME_TOKEN in kinds
    assert EXT_TOKEN in kinds


def test_all_valid_drive_letters():
    for letter in "ABCDEFGHJKLM":
        tokens = tokenize(f"{letter}:\\file.txt")
        assert tokens[0].kind == DRIVE_TOKEN


def test_folder_with_dash():
    tokens = tokenize(r"C:\Proyecto-1\file.txt")
    folder_tok = next(t for t in tokens if t.kind == FOLDER_TOKEN)
    assert folder_tok.value == "Proyecto-1"


def test_folder_with_dot():
    tokens = tokenize(r"C:\Docs.v2\file.txt")
    folder_tok = next(t for t in tokens if t.kind == FOLDER_TOKEN)
    assert folder_tok.value == "Docs.v2"


def test_filename_with_underscore():
    tokens = tokenize(r"C:\folder\archivo_1.txt")
    fn = next(t for t in tokens if t.kind == FILENAME_TOKEN)
    assert fn.value == "archivo_1"


def test_extension_3_chars():
    tokens = tokenize(r"C:\file.txt")
    ext = next(t for t in tokens if t.kind == EXT_TOKEN)
    assert ext.value == "txt"


def test_extension_1_char():
    tokens = tokenize(r"C:\file.c")
    ext = next(t for t in tokens if t.kind == EXT_TOKEN)
    assert ext.value == "c"


# ─── Casos inválidos ──────────────────────────────────────────────────────────

def test_invalid_drive_Z():
    with pytest.raises(LexerError):
        tokenize(r"Z:\file.txt")


def test_invalid_drive_I():
    with pytest.raises(LexerError):
        tokenize(r"I:\file.txt")


def test_invalid_drive_no_backslash():
    with pytest.raises(LexerError):
        tokenize(r"C:file.txt")


def test_invalid_folder_single_char():
    with pytest.raises(LexerError):
        tokenize(r"C:\a\file.txt")


def test_invalid_folder_double_dash():
    with pytest.raises(LexerError):
        tokenize(r"C:\bad--folder\file.txt")


def test_invalid_folder_double_dot():
    with pytest.raises(LexerError):
        tokenize(r"C:\..bad\file.txt")


def test_invalid_filename_leading_underscore():
    with pytest.raises(LexerError):
        tokenize(r"C:\folder\_bad.txt")


def test_invalid_filename_trailing_underscore():
    with pytest.raises(LexerError):
        tokenize(r"C:\folder\bad_.txt")


def test_invalid_filename_double_underscore():
    with pytest.raises(LexerError):
        tokenize(r"C:\folder\bad__file.txt")


def test_invalid_extension_too_long():
    with pytest.raises(LexerError):
        tokenize(r"C:\folder\file.python")


def test_invalid_no_extension():
    with pytest.raises(LexerError):
        tokenize(r"C:\folder\file")


def test_empty_path():
    with pytest.raises(LexerError):
        tokenize("")
