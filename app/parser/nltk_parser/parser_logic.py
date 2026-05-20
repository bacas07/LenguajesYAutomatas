"""
parser_logic.py
===============
Analizador Sintáctico con NLTK ChartParser.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
DEFINICIÓN FORMAL DE LA GRAMÁTICA (Chomsky Tipo 2)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

G = (V, Σ, P, S)  donde:

  V  (Variables / No Terminales) = { S, BODY, ITEM, FILE }

  Σ  (Terminales / Alfabeto)     = { DRIVE, BACKSLASH, FOLDER,
                                      FILENAME, DOT, EXT }

  S  (Símbolo Inicial)           =   S

  P  (Producciones):
    P1:  S    →  DRIVE  BODY
    P2:  BODY →  BACKSLASH  ITEM
    P3:  ITEM →  FOLDER  BODY        ← expansión recursiva (carpetas)
    P4:  ITEM →  FILE                ← reducción al archivo final
    P5:  FILE →  FILENAME  DOT  EXT

La gramática es LL(1) (sin recursividad izquierda, sin ambigüedad).
Verificación: FIRST(FOLDER BODY) ∩ FIRST(FILE) = {FOLDER} ∩ {FILENAME} = ∅
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Ref: Aho, Lam, Sethi & Ullman — "Compiladores: Principios, Técnicas y
     Herramientas", 2ª ed., Sec. 4.4 "Top-Down Parsing".
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

import nltk
from nltk import CFG
from nltk.parse import ChartParser
from nltk.tree import Tree

from app.parser.lexer.lexer import tokenize, Token, LexerError


# ─────────────────────────────────────────────────────────────────────────────
# Definición formal: G = (V, Σ, P, S)
# Concepto: Gramática Independiente del Contexto, Chomsky Tipo 2.
# Cada producción tiene la forma A → α  donde A ∈ V, α ∈ (V ∪ Σ)*.
# ─────────────────────────────────────────────────────────────────────────────

# V — No Terminales
NON_TERMINALS: List[str] = ["S", "BODY", "ITEM", "FILE"]

# Σ — Terminales (tipos de tokens producidos por el lexer)
TERMINALS: List[str] = ["DRIVE", "BACKSLASH", "FOLDER", "FILENAME", "DOT", "EXT"]

# S — Símbolo inicial
START_SYMBOL: str = "S"

# Tupla formal completa
GRAMMAR_FORMAL_TUPLE: Dict[str, object] = {
    "V":  NON_TERMINALS,
    "Σ":  TERMINALS,
    "S":  START_SYMBOL,
    "P":  [
        ("P1", "S",    ["DRIVE",     "BODY"]),
        ("P2", "BODY", ["BACKSLASH", "ITEM"]),
        ("P3", "ITEM", ["FOLDER",    "BODY"]),
        ("P4", "ITEM", ["FILE"]),
        ("P5", "FILE", ["FILENAME",  "DOT", "EXT"]),
    ],
}

# Representación para mostrar en pantalla (lhs, rhs_str, descripción académica)
PRODUCTIONS_DISPLAY: List[Tuple[str, str, str, str]] = [
    ("P1", "S",    "DRIVE  BODY",            "Símbolo inicial: unidad + cuerpo de la ruta"),
    ("P2", "BODY", "BACKSLASH  ITEM",         "Separador obligatorio antes de cada elemento"),
    ("P3", "ITEM", "FOLDER  BODY",            "Recursión: carpeta seguida de más cuerpo"),
    ("P4", "ITEM", "FILE",                    "Caso base: el elemento final es un archivo"),
    ("P5", "FILE", "FILENAME  DOT  EXT",      "Archivo = nombre + '.' + extensión"),
]


# ─────────────────────────────────────────────────────────────────────────────
# Cadena CFG para NLTK — terminales entre comillas simples
# Concepto: NLTK representa los terminales como cadenas literales.
# El ChartParser los compara contra los ítems de la secuencia de entrada.
# ─────────────────────────────────────────────────────────────────────────────

_NLTK_GRAMMAR_STRING: str = """
    S    -> 'DRIVE' BODY
    BODY -> 'BACKSLASH' ITEM
    ITEM -> 'FOLDER' BODY
    ITEM -> FILE
    FILE -> 'FILENAME' 'DOT' 'EXT'
"""


# ─────────────────────────────────────────────────────────────────────────────
# Resultado del análisis
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class NLTKParseResult:
    """
    Resultado completo del análisis con NLTK ChartParser.

    Campos:
        is_valid     — True si L(G) acepta la cadena
        tokens       — Tokens producidos por el lexer (con valores)
        token_types  — Solo los tipos de token usados como entrada al parser
        trees        — Árboles de derivación (puede haber > 1 si hay ambigüedad)
        error        — Mensaje de rechazo sintáctico (si is_valid=False)
        lexer_error  — Mensaje de error léxico (si el lexer falló)
    """
    is_valid: bool
    tokens: List[Token]
    token_types: List[str]
    trees: List[Tree]
    error: Optional[str] = None
    lexer_error: Optional[str] = None


# ─────────────────────────────────────────────────────────────────────────────
# Funciones principales
# ─────────────────────────────────────────────────────────────────────────────

def build_nltk_grammar() -> CFG:
    """
    Construye la CFG formal G = (V, Σ, P, S) con NLTK.

    /* Aplicando la definición de GIC (Chomsky Tipo 2):
       Cada producción A → α satisface A ∈ V  y  α ∈ (V ∪ Σ)*
       El símbolo inicial S ∈ V genera todo el lenguaje L(G). */
    """
    return CFG.fromstring(_NLTK_GRAMMAR_STRING)


def parse_path(path: str) -> NLTKParseResult:
    """
    Analiza una ruta Windows con el ChartParser de NLTK.

    Proceso en dos fases (pipeline clásico de compilador):

    Fase 1 — Análisis Léxico (Scanner):
        /* El analizador léxico convierte la cadena de entrada en una
           secuencia de tokens.  Cada lexema se etiqueta con su categoría
           gramatical (DRIVE, BACKSLASH, FOLDER, …).
           Ref: Aho et al., Sec. 3 "Lexical Analysis". */

    Fase 2 — Análisis Sintáctico (Parser):
        /* El ChartParser intenta construir un árbol de derivación para la
           secuencia de tipos de tokens.  Si la construcción falla, la
           cadena de tokens no pertenece al lenguaje generado por la
           gramática: w ∉ L(G).
           Ref: Aho et al., Sec. 4 "Syntax Analysis". */

    Args:
        path: Cadena a analizar (ej: r"C:\\Users\\docs\\tesis.pdf")

    Returns:
        NLTKParseResult con el árbol (o el error correspondiente).
    """
    # ── Fase 1: Análisis Léxico ──────────────────────────────────────
    # /* Aplicando el concepto de Scanner: el lexer segmenta la entrada
    #    usando los caracteres separadores ':', '\' y '.' como delimitadores
    #    y etiqueta cada parte con su categoría léxica. */
    try:
        tokens = tokenize(path)
    except LexerError as exc:
        return NLTKParseResult(
            is_valid=False,
            tokens=[],
            token_types=[],
            trees=[],
            lexer_error=str(exc),
        )

    # ── Extracción de tipos de token (sin EOF) ──────────────────────
    # /* Derivación por la Izquierda: el parser opera sobre la secuencia
    #    de categorías léxicas, no sobre los valores concretos,
    #    lo que permite generalizar el análisis a cualquier instancia
    #    del lenguaje L(G). */
    token_types: List[str] = [t.kind for t in tokens if t.kind != "$"]

    # ── Fase 2: Análisis Sintáctico con ChartParser ──────────────────
    # /* Aplicando el Algoritmo de Análisis Descendente Predictivo:
    #    El ChartParser construye el árbol de derivación expan­diendo el
    #    símbolo inicial S con las producciones de P hasta que la forma
    #    sentencial coincide con la secuencia de entrada (o se detecta
    #    un conflicto que indica rechazo). */
    grammar = build_nltk_grammar()
    parser = ChartParser(grammar)

    try:
        trees: List[Tree] = list(parser.parse(token_types))
    except ValueError as exc:
        return NLTKParseResult(
            is_valid=False,
            tokens=tokens,
            token_types=token_types,
            trees=[],
            error=(
                f"Error en el análisis sintáctico: {exc}. "
                "La secuencia de tokens no pertenece al lenguaje L(G)."
            ),
        )

    if trees:
        # /* La cadena w = token_types pertenece a L(G).
        #    El árbol de derivación prueba que w ∈ L(G) mediante la
        #    secuencia de producciones aplicadas desde S hasta las hojas. */
        return NLTKParseResult(
            is_valid=True,
            tokens=tokens,
            token_types=token_types,
            trees=trees,
        )

    # /* La secuencia de tokens no pertenece al lenguaje generado por la
    #    gramática: ningún árbol de derivación puede construirse para la
    #    entrada dada.  Conclusión: w ∉ L(G). */
    return NLTKParseResult(
        is_valid=False,
        tokens=tokens,
        token_types=token_types,
        trees=[],
        error=(
            "La secuencia de tokens no pertenece al lenguaje L(G). "
            "Ningún árbol de derivación pudo construirse para: "
            f"[ {' · '.join(token_types)} ]"
        ),
    )


def tree_to_graphviz_source(tree: Tree) -> str:
    """
    Convierte un árbol NLTK a código DOT (Graphviz) para visualización.

    /* Árbol de Derivación: representación jerárquica que muestra cómo
       el símbolo inicial S genera la cadena w aplicando las producciones
       de P en orden de derivación izquierda.
       Ref: Aho et al., Sec. 4.2 "Context-Free Grammars". */
    """
    lines: List[str] = [
        "digraph DerivationTree {",
        '    graph [rankdir=TB, bgcolor="#0e1117", fontname="Consolas"];',
        '    node  [shape=box, style="filled,rounded", fontname="Consolas",'
        '           fontsize=12, margin="0.3,0.1"];',
        '    edge  [color="#4a9eff", arrowsize=0.7];',
    ]
    counter: List[int] = [0]

    # Colores por tipo de nodo
    _nt_fill  = "#1e3a5f"   # No terminales: azul oscuro
    _nt_font  = "#93c5fd"
    _t_fill   = "#1a2e1a"   # Terminales:    verde oscuro
    _t_font   = "#6ee7b7"

    def _node_id() -> str:
        counter[0] += 1
        return f"n{counter[0]}"

    def _walk(subtree: object, parent_id: Optional[str] = None) -> None:
        nid = _node_id()
        if isinstance(subtree, Tree):
            label = subtree.label()
            lines.append(
                f'    {nid} [label="{label}", fillcolor="{_nt_fill}",'
                f' fontcolor="{_nt_font}"];'
            )
            if parent_id:
                lines.append(f"    {parent_id} -> {nid};")
            for child in subtree:
                _walk(child, nid)
        else:
            # Hoja terminal
            label = str(subtree)
            lines.append(
                f'    {nid} [label="{label}", fillcolor="{_t_fill}",'
                f' fontcolor="{_t_font}", shape=ellipse];'
            )
            if parent_id:
                lines.append(f"    {parent_id} -> {nid};")

    _walk(tree)
    lines.append("}")
    return "\n".join(lines)


def tree_to_pretty_str(tree: Tree) -> str:
    """
    Devuelve la representación textual del árbol de derivación NLTK.

    /* pretty_print() aplica el algoritmo de impresión de árboles
       parentizados, útil para verificar la estructura de derivación
       directamente en texto. */
    """
    # Capturar la salida de pretty_print
    import io, sys
    buf = io.StringIO()
    old_stdout = sys.stdout
    sys.stdout = buf
    try:
        tree.pretty_print()
    finally:
        sys.stdout = old_stdout
    return buf.getvalue()


def get_derivation_steps(tree: Tree) -> List[str]:
    """
    Extrae los pasos de derivación izquierda a partir del árbol NLTK.

    /* Derivación Izquierda (Leftmost Derivation):
       En cada paso se expande el no terminal más a la izquierda de la
       forma sentencial actual.  El árbol de derivación registra el
       orden en que las producciones fueron aplicadas. */
    """
    steps: List[str] = []
    _leftmost_derivation(tree, [], steps)
    return steps


def _leftmost_derivation(
    tree: Tree,
    current_form: List[str],
    steps: List[str],
) -> List[str]:
    """Recorre el árbol NLTK en preorden para reconstruir la derivación."""
    # Forma sentencial al entrar a este nodo
    label = tree.label() if isinstance(tree, Tree) else tree

    # Reemplazamos el primer no-terminal de current_form por sus hijos
    if isinstance(tree, Tree):
        children = []
        for child in tree:
            if isinstance(child, Tree):
                children.append(child.label())
            else:
                children.append(child)

        # Producción aplicada
        prod_str = f"{label} → {' '.join(children)}"
        steps.append(prod_str)

        # Continuar con cada hijo no-terminal
        for child in tree:
            if isinstance(child, Tree):
                _leftmost_derivation(child, [], steps)

    return steps
