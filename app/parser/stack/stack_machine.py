"""
stack_machine.py
================
Implementación manual de la máquina de pila para parsing LL(1).

Algoritmo LL(1) con pila:

    push($)
    push(S)
    token = siguiente_token()

    while pila no vacía:
        top = pila.peek()

        si top == $ y token == $:
            ACEPTAR

        si top es terminal:
            si top == token.kind:
                pila.pop()       ← MATCH
                token = siguiente_token()
            si no:
                ERROR SINTÁCTICO

        si top es no terminal:
            si M[top][token.kind] existe:
                pila.pop()
                expandir(producción)   ← push en orden inverso
            si no:
                ERROR SINTÁCTICO

Cada paso se registra en una tabla académica:
    | Paso | Pila | Entrada restante | Producción | Acción |
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict
from app.parser.grammar import Grammar, Production, EOF_TOKEN
from app.parser.lexer import Token
from app.parser.ll1.parse_table import ParseTableType


@dataclass
class StackStep:
    """Un paso del algoritmo de parsing con pila."""
    step: int
    stack: List[str]          # Estado de la pila (top izquierda)
    remaining_input: List[str]  # Tokens restantes
    current_token: str        # Token actual
    production: str           # Producción aplicada o "—"
    action: str               # "Expandir" | "Match" | "Aceptar" | "Error"
    explanation: str = ""     # Explicación académica


@dataclass
class ParseResult:
    """Resultado completo del parsing LL(1)."""
    accepted: bool
    steps: List[StackStep] = field(default_factory=list)
    error_message: str = ""
    error_position: int = 0
    applied_productions: List[Production] = field(default_factory=list)


class SyntaxError_(Exception):
    """Error sintáctico durante el parsing."""
    def __init__(self, message: str, position: int,
                 expected: str = "", received: str = "") -> None:
        super().__init__(message)
        self.position = position
        self.expected = expected
        self.received = received


def parse(
    tokens: List[Token],
    grammar: Grammar,
    table: ParseTableType,
) -> ParseResult:
    """
    Ejecuta el algoritmo de parsing LL(1) con pila.

    Args:
        tokens:  Lista de tokens del lexer (incluyendo EOF $)
        grammar: Gramática LL(1)
        table:   Tabla de parsing M[NT][T]

    Returns:
        ParseResult con todos los pasos y resultado final.
    """
    steps: List[StackStep] = []
    applied: List[Production] = []

    # ─── Inicializar pila ────────────────────────
    # Pila: [S, $]  (top = S)
    stack: List[str] = [EOF_TOKEN, grammar.start_symbol]
    token_index = 0
    step_num = 0

    def current_token() -> Token:
        return tokens[token_index]

    def stack_display() -> List[str]:
        """Retorna la pila con top a la izquierda."""
        return list(reversed(stack))

    def remaining_display() -> List[str]:
        return [t.kind for t in tokens[token_index:]]

    try:
        while True:
            top = stack[-1]  # Peek (top de la pila)
            tok = current_token()
            step_num += 1

            # ─── ACEPTAR ─────────────────────────
            if top == EOF_TOKEN and tok.kind == EOF_TOKEN:
                steps.append(StackStep(
                    step=step_num,
                    stack=stack_display(),
                    remaining_input=remaining_display(),
                    current_token=tok.kind,
                    production="—",
                    action="✅ Aceptar",
                    explanation="Pila y entrada ambas vacías (solo $). ¡Cadena aceptada!",
                ))
                return ParseResult(accepted=True, steps=steps,
                                   applied_productions=applied)

            # ─── TOP ES TERMINAL ─────────────────
            if grammar.is_terminal(top) or top == EOF_TOKEN:
                if top == tok.kind:
                    stack.pop()
                    steps.append(StackStep(
                        step=step_num,
                        stack=stack_display(),
                        remaining_input=remaining_display(),
                        current_token=tok.kind,
                        production="—",
                        action=f"🔡 Match '{tok.value}'",
                        explanation=(
                            f"El tope de la pila '{top}' coincide con el token "
                            f"actual '{tok.kind}' ({tok.value!r}). "
                            f"Se hace pop de la pila y se avanza la entrada."
                        ),
                    ))
                    token_index += 1
                else:
                    raise SyntaxError_(
                        f"Se esperaba '{top}' pero se recibió '{tok.kind}' ({tok.value!r})",
                        tok.position, top, tok.kind
                    )

            # ─── TOP ES NO TERMINAL ──────────────
            else:
                prod = table.get(top, {}).get(tok.kind)
                if prod is None:
                    raise SyntaxError_(
                        f"No hay producción para M[{top}][{tok.kind}]. "
                        f"Token inesperado '{tok.value}' en posición {tok.position}.",
                        tok.position, top, tok.kind
                    )

                stack.pop()
                # Push en orden inverso (el primero de rhs queda en el top)
                for symbol in reversed(prod.rhs):
                    stack.append(symbol)

                applied.append(prod)
                steps.append(StackStep(
                    step=step_num,
                    stack=stack_display(),
                    remaining_input=remaining_display(),
                    current_token=tok.kind,
                    production=str(prod),
                    action="📖 Expandir",
                    explanation=(
                        f"No terminal '{top}' en tope. "
                        f"Se consulta M[{top}][{tok.kind}] → {prod}. "
                        f"Se hace pop y se empuja el lado derecho en orden inverso."
                    ),
                ))

    except SyntaxError_ as e:
        steps.append(StackStep(
            step=step_num + 1,
            stack=stack_display(),
            remaining_input=remaining_display(),
            current_token=current_token().kind,
            production="—",
            action="❌ Error Sintáctico",
            explanation=str(e),
        ))
        return ParseResult(
            accepted=False,
            steps=steps,
            error_message=str(e),
            error_position=e.position,
            applied_productions=applied,
        )
