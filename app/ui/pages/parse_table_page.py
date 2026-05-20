"""Página: Tabla LL(1)."""
import streamlit as st
import pandas as pd
from app.parser.grammar import build_ll1_grammar, EOF_TOKEN
from app.parser.ll1 import build_parse_table


def render() -> None:
    st.markdown('<div class="section-title">📊 Tabla de Parsing LL(1)</div>',
                unsafe_allow_html=True)

    grammar = build_ll1_grammar()
    result = build_parse_table(grammar)

    # ─── Estado de la gramática ───────────────────
    if result.is_ll1:
        st.success("✅ **Gramática válida LL(1)** — No se detectaron conflictos.")
    else:
        st.error("❌ **Conflicto detectado en la tabla LL(1)**")
        for nt, t, p1, p2 in result.conflicts:
            st.error(f"Conflicto en M[{nt}][{t}]: `{p1}` vs `{p2}`")

    st.divider()

    # ─── Tabla ───────────────────────────────────
    st.markdown("### M[No Terminal][Terminal] → Producción")

    all_terminals = sorted(grammar.terminals | {EOF_TOKEN})
    non_terminals = sorted(grammar.non_terminals)

    table_data: dict = {}
    for nt in non_terminals:
        row = {}
        for t in all_terminals:
            prod = result.table.get(nt, {}).get(t)
            if prod:
                rhs = " ".join(prod.rhs) if prod.rhs else "ε"
                row[t] = f"{prod.lhs} → {rhs}"
            else:
                row[t] = "—"
        table_data[nt] = row

    df = pd.DataFrame(table_data).T
    df.index.name = "NT \\ T"

    # Estilos: resaltar celdas con producción
    def highlight_cells(val: str) -> str:
        if val == "—":
            return "color: #4b5563; background-color: #111827;"
        return "color: #86efac; background-color: #14532d; font-weight: bold;"

    styled_df = df.style.applymap(highlight_cells)
    st.dataframe(styled_df, use_container_width=True)

    st.divider()

    # ─── Cómo se construye ────────────────────────
    with st.expander("📖 ¿Cómo se construye la Tabla LL(1)?"):
        st.markdown("""
**Algoritmo de construcción M[A][a]:**

Para cada producción $A \\rightarrow \\alpha$:

1. Para cada terminal $a \\in FIRST(\\alpha) \\setminus \\{\\varepsilon\\}$:
   $$M[A][a] = A \\rightarrow \\alpha$$

2. Si $\\varepsilon \\in FIRST(\\alpha)$:
   Para cada $b \\in FOLLOW(A)$:
   $$M[A][b] = A \\rightarrow \\alpha$$

3. Si en alguna celda se intenta colocar **más de una producción**:
   → **Conflicto**: la gramática NO es LL(1)
        """)

    # ─── Producciones numeradas ───────────────────
    st.markdown("### Producciones de la Gramática LL(1)")
    for prod in grammar.productions:
        rhs = " ".join(prod.rhs) if prod.rhs else "ε"
        st.markdown(f"- **P{prod.index+1}:** `{prod.lhs} → {rhs}` — *{prod.description}*")
