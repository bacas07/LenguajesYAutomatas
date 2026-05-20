"""
first_follow.py
===============
Cálculo automático de conjuntos FIRST y FOLLOW para gramáticas LL(1).

Algoritmos implementados:
  - FIRST(X):  Si X es terminal → {X}
               Si X → ε existe  → agrega ε
               Si X → Y1 Y2...  → agrega FIRST(Y1) \ {ε}, luego si ε ∈ FIRST(Y1), agrega FIRST(Y2)...
  - FOLLOW(A): Para el símbolo inicial, agrega $
               Si A aparece en B → αAβ, agrega FIRST(β) \ {ε} a FOLLOW(A)
               Si A aparece en B → αA o β puede derivar ε, agrega FOLLOW(B)
"""

from typing import Dict, Set
from app.parser.grammar import Grammar, Production, EOF_TOKEN

EPSILON = "ε"


def compute_first(grammar: Grammar) -> Dict[str, Set[str]]:
    """
    Calcula FIRST para cada símbolo de la gramática.

    FIRST(X) = conjunto de terminales que pueden aparecer
               como primer símbolo en alguna cadena derivable de X.
    """
    first: Dict[str, Set[str]] = {}

    # Inicializar: terminales → {terminal}, no terminales → {}
    for t in grammar.terminals:
        first[t] = {t}
    first[EOF_TOKEN] = {EOF_TOKEN}
    for nt in grammar.non_terminals:
        first[nt] = set()

    changed = True
    while changed:
        changed = False
        for prod in grammar.productions:
            # Producción ε
            if not prod.rhs:
                if EPSILON not in first[prod.lhs]:
                    first[prod.lhs].add(EPSILON)
                    changed = True
                continue

            # Calcular FIRST de la secuencia rhs
            rhs_first = _first_of_sequence(prod.rhs, first)
            before = len(first[prod.lhs])
            first[prod.lhs] |= rhs_first
            if len(first[prod.lhs]) != before:
                changed = True

    return first


def _first_of_sequence(
    sequence: list,
    first: Dict[str, Set[str]],
) -> Set[str]:
    """
    Calcula FIRST de una secuencia de símbolos.

    FIRST(X1 X2 ... Xn):
      - Toma FIRST(X1) \ {ε}
      - Si ε ∈ FIRST(X1), agrega FIRST(X2) \ {ε}, etc.
      - Si todos pueden derivar ε, agrega ε
    """
    result: Set[str] = set()
    all_nullable = True

    for symbol in sequence:
        sym_first = first.get(symbol, set())
        result |= (sym_first - {EPSILON})
        if EPSILON not in sym_first:
            all_nullable = False
            break

    if all_nullable:
        result.add(EPSILON)

    return result


def compute_follow(
    grammar: Grammar,
    first: Dict[str, Set[str]],
) -> Dict[str, Set[str]]:
    """
    Calcula FOLLOW para cada no terminal de la gramática.

    FOLLOW(A) = conjunto de terminales que pueden aparecer
                inmediatamente a la derecha de A en alguna forma sentencial.

    Reglas:
      1. $ ∈ FOLLOW(S)  (S = símbolo inicial)
      2. Si A → αBβ entonces FIRST(β) \ {ε} ⊆ FOLLOW(B)
      3. Si A → αB  o  A → αBβ con ε ∈ FIRST(β)
         entonces FOLLOW(A) ⊆ FOLLOW(B)
    """
    follow: Dict[str, Set[str]] = {nt: set() for nt in grammar.non_terminals}
    follow[grammar.start_symbol].add(EOF_TOKEN)

    changed = True
    while changed:
        changed = False
        for prod in grammar.productions:
            trailer = set(follow[prod.lhs])  # FOLLOW del lado izquierdo

            # Recorrer rhs de derecha a izquierda
            for symbol in reversed(prod.rhs):
                if grammar.is_non_terminal(symbol):
                    before = len(follow[symbol])
                    follow[symbol] |= trailer
                    if len(follow[symbol]) != before:
                        changed = True
                    # Actualizar trailer
                    sym_first = first.get(symbol, set())
                    if EPSILON in sym_first:
                        trailer = trailer | (sym_first - {EPSILON})
                    else:
                        trailer = sym_first - {EPSILON}
                else:
                    # Es terminal — trailer se convierte en {terminal}
                    trailer = first.get(symbol, {symbol}) - {EPSILON}

    return follow
