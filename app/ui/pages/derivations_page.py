"""Página: Derivaciones Izquierda y Derecha."""
import streamlit as st
from app.parser.validators import validate_path
from app.parser.derivations import format_leftmost_derivation


def render() -> None:
    st.markdown('<div class="section-title">🌿 Derivaciones</div>',
                unsafe_allow_html=True)

    path_input = st.text_input(
        "Ruta para derivar:",
        value=r"C:\Users\mateo\archivo.txt",
    )

    if not path_input.strip():
        return

    result = validate_path(path_input)

    if result.lex_error:
        st.error(f"Error Léxico: {result.lex_error}")
        return

    if not result.is_valid:
        st.error(f"Cadena inválida — no se pueden generar derivaciones.\n{result.parse_error}")
        return

    st.success("✅ Cadena válida — derivaciones generadas")
    st.divider()

    tab1, tab2, tab3 = st.tabs(["Derivación Izquierda", "Derivación Derecha", "Teoría"])

    with tab1:
        st.markdown("### Derivación Izquierda (Leftmost)")
        st.markdown("""
> En cada paso se expande el **no terminal más a la izquierda** de la forma sentencial.
> Esta es exactamente la secuencia de pasos del parser LL(1).
        """)

        from app.parser.grammar import build_ll1_grammar
        grammar = build_ll1_grammar()
        pr = result.parse_result

        if not pr or not pr.applied_productions:
            st.warning("No hay producciones aplicadas.")
        else:
            # Paso 0: S
            st.markdown('<div class="academic-box">', unsafe_allow_html=True)
            st.code(f"S\n" + format_leftmost_derivation(grammar, pr.applied_productions),
                    language="text")
            st.markdown('</div>', unsafe_allow_html=True)

            st.divider()
            st.markdown("#### Pasos Detallados")

            from app.parser.derivations import build_leftmost_derivation
            steps = build_leftmost_derivation(grammar, pr.applied_productions)
            for step in steps:
                form_str = " ".join(step.sentential_form) if step.sentential_form else "ε"
                st.markdown(
                    f"**Paso {step.step}:** `{form_str}`  "
                    f"<span style='color:#94a3b8;font-size:12px'>← {step.production_applied}</span>",
                    unsafe_allow_html=True,
                )

    with tab2:
        st.markdown("### Derivación Derecha (Rightmost)")
        st.markdown("""
> En cada paso se expande el **no terminal más a la derecha** de la forma sentencial.
        """)

        pr = result.parse_result
        if not pr or not pr.applied_productions:
            st.warning("No hay producciones aplicadas.")
        else:
            from app.parser.derivations import build_rightmost_derivation
            from app.parser.grammar import build_ll1_grammar
            grammar = build_ll1_grammar()
            steps = build_rightmost_derivation(grammar, pr.applied_productions)

            if not steps:
                st.info("Derivación derecha no disponible para esta entrada.")
            else:
                st.markdown('<div class="academic-box">', unsafe_allow_html=True)
                lines = ["S"]
                for step in steps:
                    form_str = " ".join(step.sentential_form) if step.sentential_form else "ε"
                    lines.append(f"  ⇒  {form_str}   [{step.production_applied}]")
                st.code("\n".join(lines), language="text")
                st.markdown('</div>', unsafe_allow_html=True)

    with tab3:
        st.markdown("### Teoría de Derivaciones")
        st.markdown("""
#### Derivación Izquierda

$$S \\overset{lm}{\\Rightarrow} w$$

En la derivación izquierda, en **cada paso** se expande el **no terminal más a la izquierda**.

El parser LL(1) produce EXACTAMENTE la derivación izquierda porque:
- Procesa la entrada de izquierda a derecha
- Mantiene en la pila los símbolos pendientes en orden
- Siempre expande el símbolo en el tope (que corresponde al NT más izquierdo)

#### Derivación Derecha

$$S \\overset{rm}{\\Rightarrow} w$$

En la derivación derecha, en **cada paso** se expande el **no terminal más a la derecha**.

Los parsers **LR(1)** producen la derivación derecha en orden inverso.

#### Relación

Para cada cadena $w \\in L(G)$:
- Existe al menos una derivación izquierda y una derecha
- Si la gramática es **no ambigua**, cada cadena tiene exactamente **una** derivación de cada tipo
- El árbol de derivación es el mismo para ambas (solo cambia el orden de expansión)
        """)
