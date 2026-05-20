"""
validators.py
=============
Validadores de alto nivel que coordinan lexer + parser.
"""

from dataclasses import dataclass
from typing import List, Optional
from app.parser.grammar import build_ll1_grammar
from app.parser.lexer import tokenize, LexerError, Token
from app.parser.ll1.parse_table import build_parse_table
from app.parser.stack import parse, ParseResult
from app.parser.derivations import (
    build_leftmost_derivation,
    build_rightmost_derivation,
    DerivationStep,
)
from app.parser.syntax_tree import SyntaxTree


@dataclass
class ValidationResult:
    """Resultado completo de validar una ruta."""
    path: str
    is_valid: bool
    tokens: List[Token]
    parse_result: Optional[ParseResult]
    leftmost_derivation: List[DerivationStep]
    rightmost_derivation: List[DerivationStep]
    syntax_tree: Optional[SyntaxTree]
    lex_error: str = ""
    parse_error: str = ""


def validate_path(path: str) -> ValidationResult:
    """
    Valida una ruta Windows aplicando el pipeline completo:
    Lexer → Parser LL(1) → Árbol Sintáctico → Derivaciones.
    """
    grammar = build_ll1_grammar()
    table_result = build_parse_table(grammar)

    # ─── Análisis Léxico ─────────────────────
    try:
        tokens = tokenize(path)
    except LexerError as e:
        return ValidationResult(
            path=path,
            is_valid=False,
            tokens=[],
            parse_result=None,
            leftmost_derivation=[],
            rightmost_derivation=[],
            syntax_tree=None,
            lex_error=str(e),
        )

    # ─── Parsing LL(1) ───────────────────────
    parse_result = parse(tokens, grammar, table_result.table)

    leftmost: List[DerivationStep] = []
    rightmost: List[DerivationStep] = []
    tree: Optional[SyntaxTree] = None

    if parse_result.accepted:
        leftmost = build_leftmost_derivation(grammar, parse_result.applied_productions)
        rightmost = build_rightmost_derivation(grammar, parse_result.applied_productions)

        tree = SyntaxTree()
        tree.build(grammar, parse_result.applied_productions, tokens)

    return ValidationResult(
        path=path,
        is_valid=parse_result.accepted,
        tokens=tokens,
        parse_result=parse_result,
        leftmost_derivation=leftmost,
        rightmost_derivation=rightmost,
        syntax_tree=tree,
        parse_error=parse_result.error_message if not parse_result.accepted else "",
    )
