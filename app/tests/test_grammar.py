"""
tests/test_grammar.py
Tests unitarios para la definición de gramática GIC.
"""
import pytest
from app.parser.grammar import (
    build_ll1_grammar, build_original_grammar,
    Grammar, Production,
    DRIVE_TOKEN, BACKSLASH_TOKEN, FOLDER_TOKEN,
    FILENAME_TOKEN, DOT_TOKEN, EXT_TOKEN, EOF_TOKEN,
)


def test_ll1_grammar_non_terminals():
    g = build_ll1_grammar()
    assert "S" in g.non_terminals
    assert "BODY" in g.non_terminals
    assert "ITEM" in g.non_terminals
    assert "FILE" in g.non_terminals


def test_ll1_grammar_terminals():
    g = build_ll1_grammar()
    assert DRIVE_TOKEN in g.terminals
    assert BACKSLASH_TOKEN in g.terminals
    assert FOLDER_TOKEN in g.terminals
    assert FILENAME_TOKEN in g.terminals
    assert DOT_TOKEN in g.terminals
    assert EXT_TOKEN in g.terminals


def test_ll1_grammar_start_symbol():
    g = build_ll1_grammar()
    assert g.start_symbol == "S"


def test_ll1_grammar_production_count():
    g = build_ll1_grammar()
    assert len(g.productions) == 5


def test_ll1_grammar_s_production():
    g = build_ll1_grammar()
    s_prods = g.get_productions_for("S")
    assert len(s_prods) == 1
    assert s_prods[0].rhs == [DRIVE_TOKEN, "BODY"]


def test_ll1_grammar_body_production():
    g = build_ll1_grammar()
    body_prods = g.get_productions_for("BODY")
    assert len(body_prods) == 1
    assert body_prods[0].rhs == [BACKSLASH_TOKEN, "ITEM"]


def test_ll1_grammar_item_productions():
    g = build_ll1_grammar()
    item_prods = g.get_productions_for("ITEM")
    assert len(item_prods) == 2


def test_ll1_grammar_file_production():
    g = build_ll1_grammar()
    file_prods = g.get_productions_for("FILE")
    assert len(file_prods) == 1
    assert file_prods[0].rhs == [FILENAME_TOKEN, DOT_TOKEN, EXT_TOKEN]


def test_original_grammar_has_left_recursion():
    g = build_original_grammar()
    path_prods = g.get_productions_for("PATH")
    # PATH → PATH BACKSLASH FOLDER (recursión izquierda)
    left_recursive = any(p.rhs and p.rhs[0] == "PATH" for p in path_prods)
    assert left_recursive


def test_production_str():
    p = Production("S", ["A", "B", "C"], 0)
    assert "S" in str(p)
    assert "→" in str(p)


def test_production_epsilon_str():
    p = Production("PATH", [], 0)
    assert "ε" in str(p)


def test_is_terminal():
    g = build_ll1_grammar()
    assert g.is_terminal(DRIVE_TOKEN)
    assert not g.is_terminal("S")
    assert not g.is_terminal("BODY")


def test_is_non_terminal():
    g = build_ll1_grammar()
    assert g.is_non_terminal("S")
    assert g.is_non_terminal("BODY")
    assert g.is_non_terminal("ITEM")
    assert not g.is_non_terminal(DRIVE_TOKEN)
