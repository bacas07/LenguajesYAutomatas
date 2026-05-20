"""
grammar_definition.py
=====================
Define la Gramática Independiente del Contexto (GIC) formal para rutas Windows.

G = (V, Σ, S, P) donde:
  V  = Conjunto de No Terminales
  Σ  = Conjunto de Terminales (alfabeto)
  S  = Símbolo inicial
  P  = Producciones

Reglas del lenguaje:
  - Unidad: A-M (sin I, sin N-Z)
  - Carpetas: [a-zA-Z0-9][a-zA-Z0-9.\-]+ (mín 2 chars, sin -- ni ..)
  - Archivos: nombre + extensión separados por "."
  - Extensión: 1-3 chars alfanuméricos
"""

from dataclasses import dataclass, field
from typing import List, Dict, Set, Tuple


# ──────────────────────────────────────────────
# Tipos de tokens del lexer
# ──────────────────────────────────────────────
DRIVE_TOKEN = "DRIVE"          # C:\ D:\ etc.
FOLDER_TOKEN = "FOLDER"        # Users, Proyecto-1
FILENAME_TOKEN = "FILENAME"    # archivo_1, tesisFinal
EXT_TOKEN = "EXT"              # txt, pdf, py
BACKSLASH_TOKEN = "BACKSLASH"  # \
DOT_TOKEN = "DOT"              # .
EOF_TOKEN = "$"                # Fin de cadena


@dataclass
class Production:
    """Representa una producción de la gramática: lhs → rhs"""
    lhs: str                        # Lado izquierdo (no terminal)
    rhs: List[str]                  # Lado derecho (lista de símbolos)
    index: int = 0                  # Número de producción
    description: str = ""           # Descripción académica

    def __str__(self) -> str:
        rhs_str = " ".join(self.rhs) if self.rhs else "ε"
        return f"{self.lhs} → {rhs_str}"

    def to_latex(self) -> str:
        rhs_str = " ".join(self.rhs) if self.rhs else r"\varepsilon"
        return f"{self.lhs} \\rightarrow {rhs_str}"


@dataclass
class Grammar:
    """
    Gramática Independiente del Contexto formal.

    Estructura académica:
        G = (V, Σ, S, P)
    """
    non_terminals: Set[str] = field(default_factory=set)
    terminals: Set[str] = field(default_factory=set)
    start_symbol: str = "S"
    productions: List[Production] = field(default_factory=list)

    def get_productions_for(self, nt: str) -> List[Production]:
        """Retorna todas las producciones cuyo lado izquierdo es 'nt'."""
        return [p for p in self.productions if p.lhs == nt]

    def is_terminal(self, symbol: str) -> bool:
        return symbol in self.terminals or symbol == EOF_TOKEN

    def is_non_terminal(self, symbol: str) -> bool:
        return symbol in self.non_terminals


# ──────────────────────────────────────────────
# GRAMÁTICA ORIGINAL (con recursión izquierda)
# ──────────────────────────────────────────────
def build_original_grammar() -> Grammar:
    """
    Gramática original ANTES de transformaciones LL(1).

    Nota: PATH tiene recursión izquierda implícita
    que puede generar ambigüedad.

    S    → DRIVE PATH FILE
    PATH → PATH BACKSLASH FOLDER | ε
    FILE → FILENAME DOT EXT
    """
    g = Grammar(
        non_terminals={"S", "PATH", "FILE"},
        terminals={DRIVE_TOKEN, FOLDER_TOKEN, FILENAME_TOKEN,
                   EXT_TOKEN, BACKSLASH_TOKEN, DOT_TOKEN},
        start_symbol="S",
    )

    prods = [
        Production("S",    ["DRIVE", "PATH", "FILE"],
                   0, "Ruta completa = unidad + camino + archivo"),
        Production("PATH", ["PATH", "BACKSLASH", "FOLDER"],
                   1, "PATH con recursión izquierda (ambigua)"),
        Production("PATH", [],
                   2, "PATH puede ser vacío (ε)"),
        Production("FILE", ["FILENAME", "DOT", "EXT"],
                   3, "Archivo = nombre + punto + extensión"),
    ]
    for i, p in enumerate(prods):
        p.index = i
    g.productions = prods
    return g


# ──────────────────────────────────────────────
# GRAMÁTICA LL(1) (después de transformaciones)
# ──────────────────────────────────────────────
def build_ll1_grammar() -> Grammar:
    """
    Gramática transformada para LL(1).

    Diseño:
      S    → DRIVE BODY
      BODY → BACKSLASH ITEM
      ITEM → FOLDER BODY | FILE
      FILE → FILENAME DOT EXT

    Esta gramática es LL(1) porque:
    - Después de BACKSLASH, el siguiente token determina:
        FOLDER → ITEM → FOLDER BODY (continuar carpetas)
        FILENAME → ITEM → FILE (terminar con archivo)
    - No hay recursión izquierda
    - No hay conflictos FIRST/FOLLOW

    Producciones:
    P1: S    → DRIVE BODY
    P2: BODY → BACKSLASH ITEM
    P3: ITEM → FOLDER BODY
    P4: ITEM → FILE
    P5: FILE → FILENAME DOT EXT
    """
    g = Grammar(
        non_terminals={"S", "BODY", "ITEM", "FILE"},
        terminals={DRIVE_TOKEN, FOLDER_TOKEN, FILENAME_TOKEN,
                   EXT_TOKEN, BACKSLASH_TOKEN, DOT_TOKEN, EOF_TOKEN},
        start_symbol="S",
    )

    prods = [
        Production("S",    ["DRIVE", "BODY"],
                   0, "Ruta = unidad + cuerpo"),
        Production("BODY", ["BACKSLASH", "ITEM"],
                   1, "Cuerpo = separador + elemento"),
        Production("ITEM", ["FOLDER", "BODY"],
                   2, "Elemento es carpeta → continuar"),
        Production("ITEM", ["FILE"],
                   3, "Elemento es archivo → terminar"),
        Production("FILE", ["FILENAME", "DOT", "EXT"],
                   4, "Archivo: nombre.extensión"),
    ]
    for i, p in enumerate(prods):
        p.index = i
    g.productions = prods
    return g


# ──────────────────────────────────────────────
# Metadatos académicos
# ──────────────────────────────────────────────
TRANSFORMATIONS_APPLIED = [
    {
        "name": "Eliminación de Recursión Izquierda",
        "original": "S    → DRIVE PATH FILE\nPATH → PATH BACKSLASH FOLDER | ε\nFILE → BACKSLASH FILENAME . EXT",
        "transformed": "S    → DRIVE BODY\nBODY → BACKSLASH ITEM\nITEM → FOLDER BODY | FILE\nFILE → FILENAME . EXT",
        "explanation": (
            "La recursión izquierda en PATH → PATH BACKSLASH FOLDER impide el "
            "análisis LL(1). En lugar de usar la técnica clásica A→βA', se "
            "reestructuró la gramática introduciendo BODY e ITEM, que capturan "
            "el mismo lenguaje de forma natural y sin conflictos."
        ),
    },
    {
        "name": "Verificación de Factorización Izquierda",
        "original": "ITEM → FOLDER BODY\nITEM → FILE",
        "transformed": "Sin cambios necesarios — FOLDER y FILENAME son tokens distintos",
        "explanation": (
            "Las dos producciones de ITEM comienzan con FOLDER y FILE "
            "respectivamente. Como FIRST(FOLDER BODY) ∩ FIRST(FILE) = ∅, "
            "no hay conflicto y no se requiere factorización izquierda."
        ),
    },
    {
        "name": "Verificación LL(1)",
        "original": "Tabla M[NT][T] con posibles conflictos",
        "transformed": "Tabla LL(1) sin conflictos — is_ll1 = True",
        "explanation": (
            "La gramática resultante es LL(1): para cada par (NT, T) la tabla "
            "tiene como máximo una producción. El parser puede decidir con "
            "exactamente 1 token de lookahead en cada paso."
        ),
    },
]

NON_TERMINAL_DESCRIPTIONS = {
    "S":    "Símbolo inicial. Representa una ruta Windows completa.",
    "BODY": "Cuerpo de la ruta. Siempre comienza con '\\'. Contiene carpetas y/o archivo.",
    "ITEM": "Elemento tras el '\\'. Puede ser carpeta (continúa) o archivo (termina).",
    "FILE": "Nombre de archivo seguido de punto y extensión.",
}

TERMINAL_DESCRIPTIONS = {
    DRIVE_TOKEN:    "Unidad de disco: C:\\ D:\\ etc. Solo letras A-M.",
    BACKSLASH_TOKEN: "Separador de directorios '\\'.",
    FOLDER_TOKEN:   "Nombre de carpeta: letras, dígitos, guion, punto. Mín 2 chars.",
    FILENAME_TOKEN: "Nombre de archivo: letras, dígitos, guion bajo. Sin __ al inicio/fin.",
    DOT_TOKEN:      "Punto separador entre nombre y extensión '.'.",
    EXT_TOKEN:      "Extensión del archivo: 1-3 chars alfanuméricos.",
}
