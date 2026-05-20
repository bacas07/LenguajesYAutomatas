"""Página: Gramática Formal GIC."""
import streamlit as st
import pandas as pd
from app.parser.grammar import (
    build_original_grammar, build_ll1_grammar,
    NON_TERMINAL_DESCRIPTIONS, TERMINAL_DESCRIPTIONS,
)


def render() -> None:
    st.markdown('<div class="section-title">📐 Gramática Formal G = (V, Σ, S, P)</div>',
                unsafe_allow_html=True)

    grammar = build_ll1_grammar()

    # ─── Componentes formales ─────────────────────
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 🔵 V — No Terminales")
        nt_data = [
            {"Símbolo": nt, "Descripción": NON_TERMINAL_DESCRIPTIONS.get(nt, "")}
            for nt in sorted(grammar.non_terminals)
        ]
        st.dataframe(pd.DataFrame(nt_data), use_container_width=True, hide_index=True)

    with col2:
        st.markdown("### 🟡 Σ — Terminales")
        t_data = [
            {"Token": t, "Descripción": TERMINAL_DESCRIPTIONS.get(t, t)}
            for t in sorted(grammar.terminals - {"$"})
        ]
        st.dataframe(pd.DataFrame(t_data), use_container_width=True, hide_index=True)

    st.divider()

    col3, col4 = st.columns(2)
    with col3:
        st.markdown("### 🟢 S — Símbolo Inicial")
        st.success(f"**S = {grammar.start_symbol}**")
        st.markdown("El símbolo `S` representa una **ruta Windows completa**.")

    with col4:
        st.markdown("### 📏 Parámetros del Lenguaje")
        st.metric("No Terminales |V|", len(grammar.non_terminals))
        st.metric("Terminales |Σ|", len(grammar.terminals) - 1)
        st.metric("Producciones |P|", len(grammar.productions))

    st.divider()

    # ─── Producciones ─────────────────────────────
    st.markdown("### 📋 P — Conjunto de Producciones")

    for prod in grammar.productions:
        rhs = " ".join(prod.rhs) if prod.rhs else "ε"
        with st.expander(f"P{prod.index + 1}: **{prod.lhs} → {rhs}**"):
            st.markdown(f"**Producción:** `{prod}`")
            st.markdown(f"**Descripción:** {prod.description}")
            st.markdown(f"**Índice:** {prod.index}")

    st.divider()

    # ─── Definición formal completa ───────────────
    st.markdown("### 🎓 Definición Formal Completa")
    g = build_ll1_grammar()
    nt_set = "{ " + ", ".join(sorted(g.non_terminals)) + " }"
    t_set = "{ " + ", ".join(sorted(g.terminals - {"$"})) + " }"

    st.markdown(f"""
**G = (V, Σ, S, P)** donde:

- **V** = {nt_set}
- **Σ** = {t_set}
- **S** = {g.start_symbol}
- **P** = {{
    """)

    st.markdown('<div class="academic-box">', unsafe_allow_html=True)
    for prod in g.productions:
        rhs = " ".join(prod.rhs) if prod.rhs else "ε"
        st.code(f"  P{prod.index + 1}:  {prod.lhs:8s} → {rhs}", language="text")
    st.markdown('</div>', unsafe_allow_html=True)

    # ─── Reglas del lenguaje ─────────────────────
    st.divider()
    st.markdown("### 📜 Reglas del Lenguaje — Windows Paths")

    tab_drive, tab_folder, tab_file, tab_ext = st.tabs([
        "Unidad (DRIVE)", "Carpetas (FOLDER)", "Archivos (FILENAME)", "Extensión (EXT)"
    ])

    with tab_drive:
        st.markdown("""
**Formato:** `X:\`

**Letras válidas:** A, B, C, D, E, F, G, H, J, K, L, M *(sin I)*

**Expresión regular:** `[ABCDEFGHJKLM]:`

| Válido | Inválido |
|--------|----------|
| `C:`   | `I:` (letra I) |
| `D:`   | `Z:` (fuera del rango) |
| `M:`   | `1:` (no es letra) |
        """)

    with tab_folder:
        st.markdown("""
**Reglas:**
- Puede contener: letras, dígitos, guion `-`, punto `.`
- Debe iniciar con letra o dígito
- Longitud mínima: **2 caracteres**
- Prohibido: `--` (guion doble) y `..` (punto doble)

| Válido | Inválido |
|--------|----------|
| `Users` | `a` (1 char) |
| `Proyecto-1` | `--bad` (inicia con --) |
| `Docs.v2` | `..bad` (doble punto) |
| `Mi-Carpeta` | `folder--bad` (doble guion interno) |
        """)

    with tab_file:
        st.markdown("""
**Reglas:**
- Puede contener: letras, dígitos, guion bajo `_`
- `_` NO puede iniciar ni terminar el nombre
- No puede contener `__` (doble guion bajo)

| Válido | Inválido |
|--------|----------|
| `archivo_1` | `_bad` (inicia con _) |
| `tesisFinal` | `bad_` (termina con _) |
| `doc_2025` | `bad__file` (doble __) |
        """)

    with tab_ext:
        st.markdown("""
**Reglas:**
- Solo letras y/o dígitos
- Máximo **3 caracteres**
- Mínimo **1 carácter**

| Válido | Inválido |
|--------|----------|
| `txt` | `python` (>3 chars) |
| `pdf` | `abcdef` (>3 chars) |
| `py`  | `` (vacío) |
| `mp3` | `py_3` (contiene _) |
        """)
