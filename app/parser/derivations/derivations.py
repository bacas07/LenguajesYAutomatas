"""
derivations.py
==============
Genera las derivaciones izquierda y derecha del parsing LL(1).

Derivación Izquierda (leftmost):
  En cada paso se expande el no terminal más a la IZQUIERDA.
  Es exactamente la secuencia de producciones aplicadas por el parser LL(1).

Derivación Derecha (rightmost):
  En cada paso se expande el no terminal más a la DERECHA.
  Se obtiene invirtiendo el orden de expansión en la derivación izquierda
  (para esta gramática regular, es posible reconstruirla desde el árbol).
"""

from dataclasses import dataclass
from typing import List, Optional
from app.parser.grammar import Grammar, Production


@dataclass
class DerivationStep:
    """Un paso en la derivación."""
    step: int
    sentential_form: List[str]    # Forma sentencial actual
    production_applied: str       # Producción aplicada
    expanded_nt: str              # No terminal expandido
    direction: str                # "left" | "right"

    def __str__(self) -> str:
        return " ".join(self.sentential_form)


def build_leftmost_derivation(
    grammar: Grammar,
    applied_productions: List[Production],
) -> List[DerivationStep]:
    """
    Construye la derivación izquierda a partir de las producciones aplicadas.

    El parser LL(1) siempre expande el no terminal más a la izquierda,
    por lo que la secuencia de producciones del parser ES la derivación izquierda.
    """
    steps: List[DerivationStep] = []
    current: List[str] = [grammar.start_symbol]

    for i, prod in enumerate(applied_productions):
        # Encontrar el primer no terminal en la forma sentencial
        nt_index = None
        for j, symbol in enumerate(current):
            if grammar.is_non_terminal(symbol):
                nt_index = j
                break

        if nt_index is None:
            break

        # Expandir: reemplazar el no terminal por el lado derecho de la producción
        new_form = (
            current[:nt_index]
            + prod.rhs
            + current[nt_index + 1:]
        )

        steps.append(DerivationStep(
            step=i + 1,
            sentential_form=new_form,
            production_applied=str(prod),
            expanded_nt=prod.lhs,
            direction="left",
        ))
        current = new_form

    return steps


def build_rightmost_derivation(
    grammar: Grammar,
    applied_productions: List[Production],
) -> List[DerivationStep]:
    """
    Construye la derivación derecha.

    Para obtener la derivación derecha, reconstruimos el árbol y
    expandimos en orden rightmost. En la práctica, para esta gramática
    la derivación derecha se obtiene aplicando las producciones
    en orden inverso (desde las hojas hacia la raíz).
    """
    # Obtener la derivación izquierda primero
    left_steps = build_leftmost_derivation(grammar, applied_productions)
    if not left_steps:
        return []

    # La derivación derecha se construye en orden inverso de la izquierda
    # para esta gramática (técnica de espejo para gramáticas sin ambigüedad)
    right_steps: List[DerivationStep] = []
    terminal_form = left_steps[-1].sentential_form if left_steps else []

    current: List[str] = terminal_form[:]  # Comenzar desde la forma terminal

    for i, prod in enumerate(reversed(applied_productions)):
        # En derivación derecha se contrae el último NT expandido
        # (lo identificamos buscando el rhs en la forma actual por la derecha)
        rhs = prod.rhs if prod.rhs else []
        lhs = prod.lhs

        # Buscar la ocurrencia más a la derecha del rhs en current
        idx = _find_rhs_rightmost(current, rhs, lhs)
        if idx is None:
            idx = _find_symbol_rightmost(current, lhs)
            if idx is None:
                continue
            new_form = current[:idx] + [lhs] + current[idx + 1:]
        else:
            new_form = current[:idx] + [lhs] + current[idx + len(rhs):]

        right_steps.append(DerivationStep(
            step=i + 1,
            sentential_form=new_form[:],
            production_applied=str(prod),
            expanded_nt=lhs,
            direction="right",
        ))
        current = new_form

    # Invertir para que vaya de S → ... → forma_terminal
    right_steps_reversed = list(reversed(right_steps))
    for i, s in enumerate(right_steps_reversed):
        s.step = i + 1

    return right_steps_reversed


def _find_rhs_rightmost(
    form: List[str], rhs: List[str], lhs: str
) -> Optional[int]:
    """Encuentra la posición más a la derecha donde aparece rhs en form."""
    if not rhs:
        return None
    for i in range(len(form) - len(rhs), -1, -1):
        if form[i:i + len(rhs)] == rhs:
            return i
    return None


def _find_symbol_rightmost(form: List[str], symbol: str) -> Optional[int]:
    """Encuentra la posición más a la derecha de symbol en form."""
    for i in range(len(form) - 1, -1, -1):
        if form[i] == symbol:
            return i
    return None


def format_leftmost_derivation(
    grammar: Grammar,
    applied_productions: List[Production],
) -> str:
    """Formatea la derivación izquierda como cadena académica."""
    steps = build_leftmost_derivation(grammar, applied_productions)
    if not steps:
        return f"{grammar.start_symbol}"

    lines = [grammar.start_symbol]
    for step in steps:
        form_str = " ".join(step.sentential_form) if step.sentential_form else "ε"
        lines.append(f"  ⇒  {form_str}   [{step.production_applied}]")

    return "\n".join(lines)
