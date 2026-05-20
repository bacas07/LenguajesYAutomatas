"""
tests/test_ll1.py
Tests para FIRST, FOLLOW y Tabla LL(1).
"""
import pytest
from app.parser.grammar import build_ll1_grammar, DRIVE_TOKEN, BACKSLASH_TOKEN, EOF_TOKEN, FILENAME_TOKEN
from app.parser.ll1 import compute_first, compute_follow, build_parse_table, EPSILON


@pytest.fixture
def grammar():
    return build_ll1_grammar()


@pytest.fixture
def first_sets(grammar):
    return compute_first(grammar)


@pytest.fixture
def follow_sets(grammar, first_sets):
    return compute_follow(grammar, first_sets)


# ─── FIRST ───────────────────────────────────────────────────────────────────

def test_first_terminal_is_itself(first_sets):
    assert DRIVE_TOKEN in first_sets[DRIVE_TOKEN]


def test_first_S_contains_drive(first_sets):
    assert DRIVE_TOKEN in first_sets["S"]


def test_first_BODY_contains_backslash(first_sets):
    assert BACKSLASH_TOKEN in first_sets["BODY"]


def test_first_BODY_no_epsilon(first_sets):
    assert EPSILON not in first_sets["BODY"]


def test_first_ITEM_contains_folder(first_sets):
    from app.parser.grammar import FOLDER_TOKEN
    assert FOLDER_TOKEN in first_sets["ITEM"]


def test_first_ITEM_contains_filename(first_sets):
    assert FILENAME_TOKEN in first_sets["ITEM"]


def test_first_FILE_contains_filename(first_sets):
    assert FILENAME_TOKEN in first_sets["FILE"]


# ─── FOLLOW ──────────────────────────────────────────────────────────────────

def test_follow_S_contains_eof(follow_sets):
    assert EOF_TOKEN in follow_sets["S"]


def test_follow_BODY_contains_eof(follow_sets):
    assert EOF_TOKEN in follow_sets["BODY"]


def test_follow_FILE_contains_eof(follow_sets):
    assert EOF_TOKEN in follow_sets["FILE"]


def test_follow_ITEM_contains_eof(follow_sets):
    assert EOF_TOKEN in follow_sets["ITEM"]


# ─── Tabla LL(1) ─────────────────────────────────────────────────────────────

def test_table_is_ll1(grammar):
    result = build_parse_table(grammar)
    assert result.is_ll1


def test_table_no_conflicts(grammar):
    result = build_parse_table(grammar)
    assert len(result.conflicts) == 0


def test_table_S_drive_entry(grammar):
    result = build_parse_table(grammar)
    entry = result.table.get("S", {}).get(DRIVE_TOKEN)
    assert entry is not None
    assert entry.lhs == "S"


def test_table_BODY_backslash_entry(grammar):
    result = build_parse_table(grammar)
    entry = result.table.get("BODY", {}).get(BACKSLASH_TOKEN)
    assert entry is not None
    assert entry.lhs == "BODY"


def test_table_ITEM_folder_entry(grammar):
    from app.parser.grammar import FOLDER_TOKEN
    result = build_parse_table(grammar)
    entry = result.table.get("ITEM", {}).get(FOLDER_TOKEN)
    assert entry is not None
    assert entry.lhs == "ITEM"


def test_table_ITEM_filename_entry(grammar):
    result = build_parse_table(grammar)
    entry = result.table.get("ITEM", {}).get(FILENAME_TOKEN)
    assert entry is not None
    assert entry.lhs == "ITEM"
    assert entry.rhs == ["FILE"]
