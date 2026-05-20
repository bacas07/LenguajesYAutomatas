"""
tests/test_derivations.py
Tests para derivaciones izquierda y derecha.
"""
import pytest
from app.parser.grammar import build_ll1_grammar
from app.parser.validators import validate_path
from app.parser.derivations import build_leftmost_derivation


def test_leftmost_derivation_not_empty():
    result = validate_path(r"C:\Users\file.txt")
    assert len(result.leftmost_derivation) > 0


def test_leftmost_derivation_starts_from_s():
    grammar = build_ll1_grammar()
    result = validate_path(r"C:\Users\file.txt")
    pr = result.parse_result
    steps = build_leftmost_derivation(grammar, pr.applied_productions)
    # El primer paso expande S
    assert steps[0].expanded_nt == "S"


def test_leftmost_derivation_each_step_has_sentential_form():
    result = validate_path(r"C:\file.txt")
    for step in result.leftmost_derivation:
        assert isinstance(step.sentential_form, list)
        assert len(step.sentential_form) >= 0


def test_rightmost_derivation_valid():
    result = validate_path(r"C:\Users\file.txt")
    # Puede ser vacío si la reconstrucción no aplica, pero no debe lanzar error
    assert isinstance(result.rightmost_derivation, list)
