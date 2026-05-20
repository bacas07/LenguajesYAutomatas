"""
lexer.py
========
Tokenizador (Analizador Léxico) para rutas Windows.

Convierte una cadena de texto en una secuencia de tokens
que el parser LL(1) puede procesar.

Tokens producidos:
  DRIVE     — Letra de unidad seguida de ":"  (ej: C:)
  BACKSLASH — Separador "\"
  FOLDER    — Nombre de carpeta válido
  FILENAME  — Nombre de archivo (sin extensión)
  DOT       — Punto "."
  EXT       — Extensión (1–3 chars)
  $         — Fin de entrada (EOF)
"""

import re
from dataclasses import dataclass
from typing import List, Optional

from app.parser.grammar import (
    DRIVE_TOKEN, BACKSLASH_TOKEN, FOLDER_TOKEN,
    FILENAME_TOKEN, DOT_TOKEN, EXT_TOKEN, EOF_TOKEN,
)


# ──────────────────────────────────────────────
# Patrón de unidades válidas (A-M, sin I)
# ──────────────────────────────────────────────
VALID_DRIVE_LETTERS = set("ABCDEFGHJKLM")   # Sin I (confusión con 1)

# Patrones de validación
_RE_FOLDER = re.compile(
    r'^[A-Za-z0-9]'            # debe iniciar con letra o dígito
    r'[A-Za-z0-9.\-]*'         # medio: letra, dígito, punto, guion
    r'[A-Za-z0-9]$'            # debe terminar con letra o dígito
)
_RE_FOLDER_NO_DOUBLE_DASH  = re.compile(r'--')
_RE_FOLDER_NO_DOUBLE_DOT   = re.compile(r'\.\.')

_RE_FILENAME = re.compile(
    r'^[A-Za-z0-9]'            # inicia con letra o dígito
    r'[A-Za-z0-9_]*'           # medio: alfanumérico o _
    r'[A-Za-z0-9]$'            # termina con letra o dígito
)
_RE_FILENAME_NO_DOUBLE_US  = re.compile(r'__')

_RE_EXT = re.compile(r'^[A-Za-z0-9]{1,3}$')


@dataclass(frozen=True)
class Token:
    """Representa un token léxico."""
    kind: str          # Tipo de token (ej: DRIVE, FOLDER)
    value: str         # Valor literal
    position: int      # Posición en la cadena original

    def __str__(self) -> str:
        return f"Token({self.kind}, {self.value!r}, pos={self.position})"


class LexerError(Exception):
    """Error léxico con información de posición."""
    def __init__(self, message: str, position: int, value: str = "") -> None:
        super().__init__(message)
        self.position = position
        self.value = value


def _validate_folder(name: str) -> bool:
    """Valida que 'name' sea un nombre de carpeta válido."""
    if len(name) < 2:
        return False
    if not _RE_FOLDER.match(name):
        return False
    if _RE_FOLDER_NO_DOUBLE_DASH.search(name):
        return False
    if _RE_FOLDER_NO_DOUBLE_DOT.search(name):
        return False
    return True


def _validate_filename(name: str) -> bool:
    """Valida que 'name' sea un nombre de archivo válido."""
    if len(name) < 1:
        return False
    # Si es solo 1 char no puede tener _ (lo manejaría como alfanumérico simple)
    if len(name) == 1:
        return bool(re.match(r'^[A-Za-z0-9]$', name))
    if _RE_FILENAME_NO_DOUBLE_US.search(name):
        return False
    if not _RE_FILENAME.match(name):
        return False
    return True


def _validate_extension(ext: str) -> bool:
    """Valida que 'ext' sea una extensión válida."""
    return bool(_RE_EXT.match(ext))


def tokenize(path: str) -> List[Token]:
    """
    Convierte una ruta Windows en lista de tokens.

    Algoritmo:
    1. Detectar DRIVE al inicio (letra + ":" + backslash)
    2. Dividir el resto por backslash
    3. El último segmento es el archivo (nombre.extensión)
    4. Los segmentos intermedios son carpetas
    5. Agregar EOF al final

    Raises:
        LexerError: Si la cadena no puede tokenizarse.
    """
    tokens: List[Token] = []
    pos = 0

    if not path:
        raise LexerError("Ruta vacía", 0)

    # ─── 1. DRIVE ───────────────────────────────
    # Formato esperado: X:\  (letra : backslash)
    if len(path) < 3 or path[1] != ':' or path[2] != '\\':
        raise LexerError(
            f"Se esperaba DRIVE (ej: C:\\), se recibió '{path[:3]}'",
            0, path[:3]
        )

    drive_letter = path[0].upper()
    if drive_letter not in VALID_DRIVE_LETTERS:
        raise LexerError(
            f"Unidad '{drive_letter}' no válida. Válidas: A-M (sin I)",
            0, drive_letter
        )

    tokens.append(Token(DRIVE_TOKEN, f"{drive_letter}:", 0))
    pos = 3

    # ─── 2. Segmentos del resto de la ruta ───────
    rest = path[3:]

    if not rest:
        raise LexerError("Falta el nombre de archivo", pos)

    segments = rest.split("\\")

    # Todos los segmentos excepto el último son carpetas
    # El último es el archivo (nombre.ext)
    folders = segments[:-1]
    file_segment = segments[-1]

    current_pos = pos

    for folder in folders:
        if not folder:
            raise LexerError(
                f"Separador doble '\\\\' no permitido en posición {current_pos}",
                current_pos, "\\"
            )
        if not _validate_folder(folder):
            raise LexerError(
                f"Carpeta inválida '{folder}': debe tener ≥2 chars, "
                f"iniciar con letra/dígito, sin '--' ni '..'",
                current_pos, folder
            )
        # Backslash before the folder (the \ that separates drive/previous folder)
        tokens.append(Token(BACKSLASH_TOKEN, "\\", current_pos - 1))
        tokens.append(Token(FOLDER_TOKEN, folder, current_pos))
        current_pos += len(folder) + 1  # +1 por el "\"

    # ─── 3. Archivo ──────────────────────────────
    if "." not in file_segment:
        raise LexerError(
            f"Archivo '{file_segment}' no tiene extensión (falta '.')",
            current_pos, file_segment
        )

    dot_idx = file_segment.rfind(".")
    filename = file_segment[:dot_idx]
    extension = file_segment[dot_idx + 1:]

    if not filename:
        raise LexerError("Nombre de archivo vacío antes del punto", current_pos)

    if not _validate_filename(filename):
        raise LexerError(
            f"Nombre de archivo inválido '{filename}': "
            f"no puede iniciar/terminar con '_', sin '__'",
            current_pos, filename
        )

    if not _validate_extension(extension):
        raise LexerError(
            f"Extensión inválida '{extension}': 1-3 chars alfanuméricos",
            current_pos + dot_idx + 1, extension
        )

    # Emitir backslash antes del archivo (el \ que separa de la última carpeta o de la unidad)
    tokens.append(Token(BACKSLASH_TOKEN, "\\", current_pos - 1))
    tokens.append(Token(FILENAME_TOKEN, filename, current_pos))
    tokens.append(Token(DOT_TOKEN, ".", current_pos + len(filename)))
    tokens.append(Token(EXT_TOKEN, extension, current_pos + len(filename) + 1))

    # ─── 4. EOF ──────────────────────────────────
    tokens.append(Token(EOF_TOKEN, "$", len(path)))

    return tokens
