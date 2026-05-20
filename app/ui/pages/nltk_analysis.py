"""
nltk_analysis.py
================
Página: Análisis con NLTK ChartParser.

Muestra el análisis formal completo usando la GIC definida con NLTK:
  • Tabla de Producciones P (reglas de la gramática)
  • Tokenización de la entrada
  • Árbol de derivación generado por ChartParser
  • Pasos de derivación izquierda
  • Mensaje de error con explicación jerárquica si la cadena es inválida
"""

from __future__ import annotations

from typing import List

import streamlit as st
import pandas as pd
import graphviz

from app.parser.nltk_parser.parser_logic import (
    build_nltk_grammar,
    parse_path,
    get_derivation_steps,
    tree_to_graphviz_source,
    tree_to_pretty_str,
    NON_TERMINALS,
    TERMINALS,
    START_SYMBOL,
    PRODUCTIONS_DISPLAY,
    GRAMMAR_FORMAL_TUPLE,
    NLTKParseResult,
)

# ─── Colores por tipo de token ───────────────────────────────────────────────
_TOKEN_COLORS = {
    "DRIVE":     "#fbbf24",
    "BACKSLASH": "#94a3b8",
    "FOLDER":    "#34d399",
    "FILENAME":  "#60a5fa",
    "DOT":       "#a78bfa",
    "EXT":       "#f472b6",
    "$":         "#6b7280",
}

_EXAMPLES = [
    r"C:\Users\mateo\archivo.txt",
    r"D:\Docs\tesis.pdf",
    r"A:\Proyecto-1\Docs.v2\main.py",
    r"C:\file.txt",
    r"M:\a1\readme.md",
    r"Z:\archivo.txt",
    r"C:\folder.\file.txt",
    r"C:\folder\my-file.txt",
    r"C:\a\file.txt",
]


# ─────────────────────────────────────────────────────────────────────────────
# Helpers de renderizado
# ─────────────────────────────────────────────────────────────────────────────

def _grammar_header() -> None:
    """Muestra la definición formal G = (V, Σ, P, S) con NLTK."""
    st.markdown("## 📐 Gramática Formal — G = (V, Σ, P, S)")

    cols = st.columns(3)

    with cols[0]:
        st.markdown("**V — No Terminales**")
        st.markdown(
            "<div class='academic-box'>"
            + "<br>".join(f"&nbsp;&nbsp;{nt}" for nt in NON_TERMINALS)
            + "</div>",
            unsafe_allow_html=True,
        )

    with cols[1]:
        st.markdown("**Σ — Terminales**")
        st.markdown(
            "<div class='academic-box'>"
            + "<br>".join(f"&nbsp;&nbsp;{t}" for t in TERMINALS)
            + "</div>",
            unsafe_allow_html=True,
        )

    with cols[2]:
        st.markdown("**S — Símbolo Inicial**")
        st.markdown(
            f"<div class='academic-box'>&nbsp;&nbsp;<b>{START_SYMBOL}</b></div>",
            unsafe_allow_html=True,
        )

    st.markdown("---")
    st.markdown("**P — Tabla de Producciones**")

    rows = []
    for pid, lhs, rhs_str, desc in PRODUCTIONS_DISPLAY:
        rows.append({
            "Nº": pid,
            "No Terminal (A)": lhs,
            "Producción  A → α": f"{lhs} → {rhs_str}",
            "Descripción académica": desc,
        })

    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True, hide_index=True)

    # Nota sobre LL(1)
    st.info(
        "**¿Por qué es LL(1)?**  "
        "No hay recursividad izquierda ni ambigüedad.  "
        "FIRST(FOLDER BODY) ∩ FIRST(FILE) = {FOLDER} ∩ {FILENAME} = ∅  →  "
        "una sola tabla de parsing, sin conflictos."
    )


def _render_tokens(result: NLTKParseResult) -> None:
    """Muestra los tokens con color por categoría."""
    st.markdown("### 🔤 Tokens producidos por el Scanner")

    if result.lexer_error:
        st.error(f"**Error Léxico:** {result.lexer_error}")
        return

    if not result.tokens:
        st.warning("Sin tokens.")
        return

    cols = st.columns(min(len(result.tokens), 8))
    for i, tok in enumerate(result.tokens):
        color = _TOKEN_COLORS.get(tok.kind, "#e2e8f0")
        col = cols[i % len(cols)]
        col.markdown(
            f"<div style='text-align:center; background:#1a1f2e; border-radius:8px;"
            f" padding:8px 4px; margin:2px;'>"
            f"<div style='color:{color}; font-weight:bold; font-size:0.75rem;'>{tok.kind}</div>"
            f"<div style='color:#e2e8f0; font-family:monospace; font-size:0.9rem;'>{tok.value}</div>"
            f"<div style='color:#6b7280; font-size:0.7rem;'>pos:{tok.position}</div>"
            f"</div>",
            unsafe_allow_html=True,
        )

    st.markdown(
        "<br><p style='color:#6b7280; font-size:0.8rem;'>"
        "/* El Scanner etiqueta cada lexema con su categoría gramatical. "
        "Los tipos (no los valores) son la entrada al ChartParser. */</p>",
        unsafe_allow_html=True,
    )


def _render_derivation_steps(result: NLTKParseResult) -> None:
    """Muestra los pasos de derivación izquierda."""
    if not result.trees:
        return

    tree = result.trees[0]
    steps = get_derivation_steps(tree)

    st.markdown("### 🌿 Derivación Izquierda")
    st.markdown(
        "<p style='color:#6b7280; font-size:0.85rem;'>"
        "/* Derivación Izquierda: en cada paso se expande el no terminal "
        "más a la izquierda de la forma sentencial. */</p>",
        unsafe_allow_html=True,
    )

    rows = [{"Paso": i + 1, "Producción aplicada": s} for i, s in enumerate(steps)]
    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True, hide_index=True)


def _render_tree(result: NLTKParseResult) -> None:
    """Muestra el árbol de derivación (Graphviz + texto)."""
    if not result.trees:
        return

    tree = result.trees[0]

    tab_gv, tab_txt = st.tabs(["🌳 Árbol Gráfico (Graphviz)", "📄 Árbol Textual"])

    with tab_gv:
        dot_src = tree_to_graphviz_source(tree)
        try:
            graph = graphviz.Source(dot_src)
            st.graphviz_chart(dot_src, use_container_width=True)
        except Exception as e:
            st.warning(f"No se pudo renderizar el gráfico: {e}")
            st.code(dot_src, language="dot")

        st.markdown(
            "<p style='color:#6b7280; font-size:0.8rem; margin-top:8px;'>"
            "/* Árbol de Derivación: representación jerárquica que muestra "
            "cómo S genera w aplicando las producciones de P. "
            "Nodos azules = No Terminales (V).  "
            "Nodos verdes = Terminales (Σ). */</p>",
            unsafe_allow_html=True,
        )

    with tab_txt:
        pretty = tree_to_pretty_str(tree)
        st.code(pretty, language="text")

        # Representación parentizada
        st.markdown("**Representación parentizada:**")
        st.code(str(tree), language="text")


def _render_error(result: NLTKParseResult) -> None:
    """Muestra la explicación del error sintáctico."""
    st.error("### ❌ Cadena rechazada — no pertenece a L(G)")

    if result.lexer_error:
        st.markdown(f"**Error Léxico (Scanner):** `{result.lexer_error}`")
        st.markdown(
            "> El análisis léxico falló antes de llegar al parser. "
            "La cadena contiene un lexema que no puede etiquetarse con "
            "ninguna categoría del alfabeto Σ."
        )
        return

    if result.error:
        st.markdown(f"**Diagnóstico:** `{result.error}`")

    st.markdown(
        "**Jerarquía de la GIC violada:**  \n"
        "La secuencia de tokens no puede derivarse desde el símbolo inicial **S** "
        "usando ninguna combinación de las producciones P1–P5. "
        "Esto indica que la cadena **w ∉ L(G)**."
    )

    if result.token_types:
        st.markdown("**Secuencia analizada:**")
        st.code("  ·  ".join(result.token_types), language="text")


# ─────────────────────────────────────────────────────────────────────────────
# Render principal
# ─────────────────────────────────────────────────────────────────────────────

def render() -> None:
    st.markdown(
        '<div class="section-title">🔭 Análisis NLTK ChartParser</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        "Análisis formal mediante **NLTK ChartParser** con la gramática "
        "G = (V, Σ, P, S) definida explícitamente como GIC (Chomsky Tipo 2)."
    )

    # ── Definición formal ──────────────────────────────────────────────────
    _grammar_header()

    st.markdown("---")
    st.markdown("## ⚡ Analizar Cadena")

    # ── Input ──────────────────────────────────────────────────────────────
    col_in, col_btn = st.columns([5, 1])
    with col_in:
        path = st.text_input(
            "Ruta Windows",
            placeholder=r"Ej: C:\carpeta\subcarpeta\archivo.txt",
            label_visibility="collapsed",
            key="nltk_input",
        )
    with col_btn:
        analyze = st.button("Analizar ▶", use_container_width=True, type="primary")

    # ── Ejemplos rápidos ───────────────────────────────────────────────────
    with st.expander("📋 Ejemplos rápidos"):
        ecols = st.columns(5)
        for i, ex in enumerate(_EXAMPLES):
            if ecols[i % 5].button(ex, key=f"nltk_ex_{i}", use_container_width=True):
                st.session_state["nltk_input"] = ex
                st.rerun()

    if not path or not path.strip():
        st.info(
            "💡 Introduce una ruta Windows para ver el árbol de derivación "
            "generado por NLTK ChartParser."
        )
        return

    path = path.strip()

    # ── Análisis ──────────────────────────────────────────────────────────
    with st.spinner("Construyendo árbol de derivación…"):
        result = parse_path(path)

    # ── Banner de resultado ────────────────────────────────────────────────
    if result.is_valid:
        st.markdown(
            "<div style='background:#064e3b; border:1px solid #065f46; "
            "border-radius:8px; padding:12px 20px; margin:12px 0;'>"
            "<span style='color:#6ee7b7; font-size:1.2rem; font-weight:bold;'>"
            "✅ ACEPTADA — w ∈ L(G)"
            "</span><br>"
            "<span style='color:#a7f3d0; font-size:0.9rem;'>"
            "El ChartParser construyó exitosamente el árbol de derivación.</span>"
            "</div>",
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            "<div style='background:#450a0a; border:1px solid #7f1d1d; "
            "border-radius:8px; padding:12px 20px; margin:12px 0;'>"
            "<span style='color:#fca5a5; font-size:1.2rem; font-weight:bold;'>"
            "❌ RECHAZADA — w ∉ L(G)"
            "</span></div>",
            unsafe_allow_html=True,
        )

    st.markdown("---")

    # ── Tabs de análisis ───────────────────────────────────────────────────
    if result.is_valid:
        tab_tok, tab_der, tab_tree = st.tabs([
            "🔤 Tokens",
            "🌿 Derivación Izquierda",
            "🌳 Árbol de Derivación",
        ])
        with tab_tok:
            _render_tokens(result)
        with tab_der:
            _render_derivation_steps(result)
        with tab_tree:
            _render_tree(result)
    else:
        tab_tok, tab_err = st.tabs(["🔤 Tokens", "❌ Diagnóstico"])
        with tab_tok:
            _render_tokens(result)
        with tab_err:
            _render_error(result)

    # ── Nota teórica ───────────────────────────────────────────────────────
    st.markdown("---")
    with st.expander("📖 Marco teórico — NLTK ChartParser y GIC"):
        st.markdown("""
**Gramática Independiente del Contexto (GIC) — Chomsky Tipo 2**

Una GIC se define formalmente como la tupla G = (V, Σ, P, S) donde:
- **V** — Conjunto finito de variables (no terminales)
- **Σ** — Conjunto finito de terminales (alfabeto)
- **P** — Conjunto finito de producciones de la forma A → α
- **S** — Símbolo inicial (S ∈ V)

El lenguaje generado por G es:
> L(G) = { w ∈ Σ* | S ⇒* w }

**ChartParser (NLTK)**

NLTK implementa el algoritmo de análisis por tablas (Chart Parsing), 
equivalente al algoritmo de Earley. Es capaz de analizar cualquier GIC, 
incluyendo las que son ambiguas. Para gramáticas LL(1) (como la de este 
proyecto) produce exactamente un árbol de derivación por cadena válida.

**Árbol de Derivación**

El árbol de derivación (parse tree) representa gráficamente la aplicación 
de producciones desde S hasta los terminales. Cada nodo interno es un no 
terminal; las hojas son terminales. La existencia de este árbol es la 
prueba formal de que w ∈ L(G).

**Eliminación de Recursividad Izquierda**

La producción original `ITEM → FOLDER BACKSLASH ITEM | FILE` (recursiva 
por la derecha) se reescribió como `ITEM → FOLDER BODY | FILE` con 
`BODY → BACKSLASH ITEM`, garantizando compatibilidad LL(1) sin 
recursividad izquierda.
        """)
