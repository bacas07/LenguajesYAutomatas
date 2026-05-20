"""Página: FIRST y FOLLOW."""
import streamlit as st
import pandas as pd
from app.parser.grammar import build_ll1_grammar, EOF_TOKEN
from app.parser.ll1 import compute_first, compute_follow, EPSILON


def render() -> None:
    st.markdown('<div class="section-title">∑ Conjuntos FIRST y FOLLOW</div>',
                unsafe_allow_html=True)

    grammar = build_ll1_grammar()
    first = compute_first(grammar)
    follow = compute_follow(grammar, first)

    tab1, tab2, tab3 = st.tabs(["FIRST Sets", "FOLLOW Sets", "Explicación Algoritmos"])

    with tab1:
        st.markdown("### Conjuntos FIRST")
        st.markdown("""
**FIRST(α)** = conjunto de terminales que pueden aparecer al **inicio** de alguna
cadena derivable de α. Si α puede derivar ε, entonces ε ∈ FIRST(α).
        """)

        # Tabla de FIRST para no terminales
        st.markdown("#### No Terminales")
        nt_rows = []
        for nt in sorted(grammar.non_terminals):
            f = sorted(first.get(nt, set()))
            nt_rows.append({"No Terminal": nt, "FIRST(X)": "{ " + ", ".join(f) + " }"})
        st.dataframe(pd.DataFrame(nt_rows), use_container_width=True, hide_index=True)

        # FIRST de cada producción
        st.markdown("#### FIRST de Cada Producción")
        from app.parser.ll1.first_follow import _first_of_sequence
        prod_rows = []
        for prod in grammar.productions:
            rhs = prod.rhs if prod.rhs else []
            f_rhs = _first_of_sequence(rhs, first) if rhs else {EPSILON}
            rhs_str = " ".join(rhs) if rhs else "ε"
            prod_rows.append({
                "Producción": f"{prod.lhs} → {rhs_str}",
                "FIRST(α)": "{ " + ", ".join(sorted(f_rhs)) + " }",
            })
        st.dataframe(pd.DataFrame(prod_rows), use_container_width=True, hide_index=True)

    with tab2:
        st.markdown("### Conjuntos FOLLOW")
        st.markdown("""
**FOLLOW(A)** = conjunto de terminales que pueden aparecer **inmediatamente a la derecha**
de A en alguna forma sentencial.

Reglas:
1. **$** ∈ FOLLOW(S) — el marcador de fin siempre está en el FOLLOW del símbolo inicial
2. Si **B → αAβ**, entonces FIRST(β) \\ {ε} ⊆ FOLLOW(A)
3. Si **B → αA** (o ε ∈ FIRST(β)), entonces FOLLOW(B) ⊆ FOLLOW(A)
        """)

        follow_rows = []
        for nt in sorted(grammar.non_terminals):
            f = sorted(follow.get(nt, set()))
            follow_rows.append({"No Terminal": nt, "FOLLOW(A)": "{ " + ", ".join(f) + " }"})
        st.dataframe(pd.DataFrame(follow_rows), use_container_width=True, hide_index=True)

    with tab3:
        st.markdown("### Algoritmo FIRST")
        st.code("""
# FIRST(X):
#   Base: Si X es terminal → FIRST(X) = {X}
#   Inducción:
#     Si X → ε ∈ P → agrega ε a FIRST(X)
#     Si X → Y1 Y2 ... Yk ∈ P:
#       agrega FIRST(Y1) \\ {ε}
#       Si ε ∈ FIRST(Y1): agrega FIRST(Y2) \\ {ε}
#       ... y así sucesivamente
#       Si ε ∈ FIRST(Yi) para todo i: agrega ε

def compute_first(grammar):
    first = { t: {t} for t in grammar.terminals }
    for nt in grammar.non_terminals:
        first[nt] = set()

    changed = True
    while changed:               # punto fijo
        changed = False
        for A → α in grammar.productions:
            new = first_of_sequence(α, first)
            if new - first[A]:
                first[A] |= new
                changed = True
    return first
        """, language="python")

        st.divider()
        st.markdown("### Algoritmo FOLLOW")
        st.code("""
# FOLLOW(A):
#   1. $ ∈ FOLLOW(S)
#   2. Para cada B → αAβ:
#      FIRST(β) \\ {ε} ⊆ FOLLOW(A)
#   3. Para cada B → αA (o ε ∈ FIRST(β)):
#      FOLLOW(B) ⊆ FOLLOW(A)

def compute_follow(grammar, first):
    follow = { nt: set() for nt in grammar.non_terminals }
    follow[S].add('$')

    changed = True
    while changed:               # punto fijo
        changed = False
        for B → α in grammar.productions:
            trailer = follow[B].copy()
            for X in reversed(α):
                if X in non_terminals:
                    follow[X] |= trailer
                    if ε in first[X]:
                        trailer |= first[X] - {ε}
                    else:
                        trailer = first[X] - {ε}
                else:
                    trailer = first[X] - {ε}
    return follow
        """, language="python")

        st.divider()
        st.markdown("### Resultados Calculados para Esta Gramática")
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**FIRST calculados:**")
            for nt in sorted(grammar.non_terminals):
                f = sorted(first.get(nt, set()))
                st.markdown(f"- FIRST(**{nt}**) = {{ {', '.join(f)} }}")
        with col2:
            st.markdown("**FOLLOW calculados:**")
            for nt in sorted(grammar.non_terminals):
                f = sorted(follow.get(nt, set()))
                st.markdown(f"- FOLLOW(**{nt}**) = {{ {', '.join(f)} }}")
