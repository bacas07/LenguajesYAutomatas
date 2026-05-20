"""
parse_table.py
==============
Construcción automática de la Tabla de Parsing LL(1).

Algoritmo:
  Para cada producción A → α:
    Para cada terminal a ∈ FIRST(α):
      M[A, a] = A → α
    Si ε ∈ FIRST(α):
      Para cada terminal b ∈ FOLLOW(A):
        M[A, b] = A → α

La tabla es M[No Terminal][Terminal] → Producción.

Si se intenta colocar dos producciones en la misma celda
→ conflicto: la gramática NO es LL(1).
"""

from dataclasses import dataclass, field
from typing import Dict, Optional, List, Tuple
from app.parser.grammar import Grammar, Production, EOF_TOKEN
from app.parser.ll1.first_follow import (
    compute_first, compute_follow, _first_of_sequence, EPSILON
)

# Tipo: M[no_terminal][terminal] = Production
ParseTableType = Dict[str, Dict[str, Optional[Production]]]


@dataclass
class ParseTableResult:
    """Resultado de la construcción de la tabla LL(1)."""
    table: ParseTableType
    conflicts: List[Tuple[str, str, Production, Production]] = field(default_factory=list)
    is_ll1: bool = True
    first_sets: Dict[str, set] = field(default_factory=dict)
    follow_sets: Dict[str, set] = field(default_factory=dict)


def build_parse_table(grammar: Grammar) -> ParseTableResult:
    """
    Construye la tabla de parsing LL(1) y detecta conflictos.

    Returns:
        ParseTableResult con tabla, conflictos y validez LL(1).
    """
    first = compute_first(grammar)
    follow = compute_follow(grammar, first)

    # Inicializar tabla con None
    table: ParseTableType = {
        nt: {t: None for t in grammar.terminals | {EOF_TOKEN}}
        for nt in grammar.non_terminals
    }

    conflicts: List[Tuple[str, str, Production, Production]] = []

    for prod in grammar.productions:
        # FIRST de la secuencia rhs
        if prod.rhs:
            alpha_first = _first_of_sequence(prod.rhs, first)
        else:
            alpha_first = {EPSILON}

        # Regla 1: Para cada terminal a ∈ FIRST(α) \ {ε}
        for terminal in alpha_first - {EPSILON}:
            if terminal in table[prod.lhs]:
                if table[prod.lhs][terminal] is not None:
                    conflicts.append(
                        (prod.lhs, terminal, table[prod.lhs][terminal], prod)
                    )
                table[prod.lhs][terminal] = prod

        # Regla 2: Si ε ∈ FIRST(α), usar FOLLOW(A)
        if EPSILON in alpha_first:
            for terminal in follow[prod.lhs]:
                if terminal in table[prod.lhs]:
                    if table[prod.lhs][terminal] is not None:
                        conflicts.append(
                            (prod.lhs, terminal, table[prod.lhs][terminal], prod)
                        )
                    table[prod.lhs][terminal] = prod

    return ParseTableResult(
        table=table,
        conflicts=conflicts,
        is_ll1=len(conflicts) == 0,
        first_sets=first,
        follow_sets=follow,
    )
