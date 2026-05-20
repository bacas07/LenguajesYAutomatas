"""Página: Gramática LL(1) y transformaciones."""
import streamlit as st
from app.parser.grammar import (
    build_original_grammar, build_ll1_grammar,
    TRANSFORMATIONS_APPLIED,
)


def render() -> None:
    st.markdown('<div class="section-title">⚙️ Gramática LL(1) — Transformaciones</div>',
                unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs([
        "Gramática Original", "Transformaciones", "Gramática LL(1)"
    ])

    with tab1:
        st.markdown("### Gramática Original (antes de transformar)")
        original = build_original_grammar()

        st.markdown("""
> ⚠️ Esta gramática **NO es LL(1)** porque PATH tiene recursión izquierda:
> `PATH → PATH BACKSLASH FOLDER`
        """)

        st.markdown('<div class="academic-box">', unsafe_allow_html=True)
        for prod in original.productions:
            rhs = " ".join(prod.rhs) if prod.rhs else "ε"
            st.code(f"  {prod.lhs:8s} → {rhs}", language="text")
        st.markdown('</div>', unsafe_allow_html=True)

        st.error("""
**Problema detectado: Recursión Izquierda**

`PATH → PATH BACKSLASH FOLDER`

Un parser LL(1) intentaría expandir PATH viendo el símbolo siguiente.
Pero PATH puede comenzar con PATH, lo que causa un **bucle infinito**.
        """)

    with tab2:
        st.markdown("### Transformaciones Aplicadas")

        for i, t in enumerate(TRANSFORMATIONS_APPLIED):
            with st.expander(f"Transformación {i+1}: **{t['name']}**", expanded=True):
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown("**Antes:**")
                    st.code(t["original"], language="text")
                with col2:
                    st.markdown("**Después:**")
                    st.code(t["transformed"], language="text")

                st.info(t["explanation"])

        st.divider()
        st.markdown("### Técnica: Reestructuración para LL(1)")
        st.markdown("""
La gramática original tenía **recursión izquierda** en PATH que impedía el análisis LL(1).

La solución adoptada fue reestructurar usando un no terminal auxiliar `BODY` e `ITEM`:

| Original | Transformado LL(1) |
|----------|-------------------|
| `S    → DRIVE PATH FILE` | `S    → DRIVE BODY` |
| `PATH → PATH \\ FOLDER` | `BODY → \\ ITEM` |
| `PATH → ε` | `ITEM → FOLDER BODY` |
| `FILE → FILENAME . EXT` | `ITEM → FILE` |
| | `FILE → FILENAME . EXT` |

**Ventaja:** Después de cada `\\`, el parser puede decidir con 1 token:
- Si es `FOLDER` → aplicar `ITEM → FOLDER BODY`
- Si es `FILENAME` → aplicar `ITEM → FILE`
        """)

    with tab3:
        st.markdown("### Gramática LL(1) Final")
        ll1 = build_ll1_grammar()

        st.success("✅ Esta gramática **SÍ es LL(1)** — sin recursión izquierda, sin ambigüedad.")

        st.markdown('<div class="academic-box">', unsafe_allow_html=True)
        for prod in ll1.productions:
            rhs = " ".join(prod.rhs) if prod.rhs else "ε"
            st.code(f"  P{prod.index+1}:  {prod.lhs:8s} → {rhs}    # {prod.description}",
                    language="text")
        st.markdown('</div>', unsafe_allow_html=True)

        st.divider()
        st.markdown("### Verificación LL(1)")
        st.markdown("""
Para que una gramática sea LL(1) debe cumplir:

1. **Sin recursión izquierda** ✅ — Eliminada con la transformación PATH'
2. **Sin ambigüedad** ✅ — Una sola producción posible por (NT, T)
3. **Condición FIRST/FIRST** ✅ — Para cada NT, los FIRST de sus alternativas son disjuntos
4. **Condición FIRST/FOLLOW** ✅ — Si ε ∈ FIRST(α), entonces FIRST(α) ∩ FOLLOW(NT) = ∅

La verificación formal se realiza en la página **Tabla LL(1)**.
        """)
