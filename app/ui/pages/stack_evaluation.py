"""Página: Evaluación con Pila."""
import streamlit as st
import pandas as pd
from app.parser.validators import validate_path

SAMPLE_PATHS = [
    r"C:\Users\mateo\archivo.txt",
    r"D:\Docs\tesis.pdf",
    r"C:\file.txt",
]


def render() -> None:
    st.markdown('<div class="section-title">📦 Evaluación con Pila (Stack)</div>',
                unsafe_allow_html=True)

    academic_mode = st.checkbox("📚 Mostrar Explicación Académica por Paso", value=False)

    col1, col2 = st.columns([3, 1])
    with col1:
        path_input = st.text_input(
            "Ruta a analizar:",
            value=r"C:\Users\mateo\archivo.txt",
        )
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        sample = st.selectbox("Ejemplos:", ["—"] + SAMPLE_PATHS,
                               label_visibility="collapsed")
    if sample != "—":
        path_input = sample

    if not path_input.strip():
        return

    result = validate_path(path_input)

    if result.lex_error:
        st.error(f"Error Léxico: {result.lex_error}")
        return

    pr = result.parse_result
    if not pr:
        return

    # ─── Estado ───────────────────────────────────
    if result.is_valid:
        st.success("✅ Cadena Aceptada")
    else:
        st.error("❌ Cadena Rechazada")
        if pr.error_message:
            st.error(pr.error_message)

    st.divider()

    # ─── Tabla de pasos ───────────────────────────
    st.markdown("### 📋 Traza de la Pila — Tabla de Pasos LL(1)")
    st.markdown("""
> Leyenda: **top de pila** = lado izquierdo | **Entrada** = tokens restantes
    """)

    rows = []
    for step in pr.steps:
        rows.append({
            "Paso": step.step,
            "Pila (top→)": " ".join(step.stack),
            "Entrada Restante": " ".join(step.remaining_input),
            "Token Actual": step.current_token,
            "Producción": step.production,
            "Acción": step.action,
        })

    df = pd.DataFrame(rows)

    def color_action(val: str) -> str:
        if "Aceptar" in val:
            return "background-color: #052e16; color: #4ade80; font-weight: bold"
        if "Error" in val:
            return "background-color: #450a0a; color: #f87171; font-weight: bold"
        if "Match" in val:
            return "background-color: #172554; color: #93c5fd"
        if "Expandir" in val:
            return "background-color: #1c1917; color: #fcd34d"
        return ""

    styled = df.style.applymap(color_action, subset=["Acción"])
    st.dataframe(styled, use_container_width=True, hide_index=True)

    # ─── Detalle académico paso a paso ────────────
    if academic_mode:
        st.divider()
        st.markdown("### 🎓 Detalle Académico — Paso a Paso")

        for step in pr.steps:
            action_icon = "📖" if "Expandir" in step.action else \
                          "🔡" if "Match" in step.action else \
                          "✅" if "Aceptar" in step.action else "❌"

            with st.expander(
                f"Paso {step.step} — {step.action} | Token: `{step.current_token}`"
            ):
                col1, col2, col3 = st.columns(3)
                col1.metric("Tope de Pila", step.stack[0] if step.stack else "—")
                col2.metric("Token Actual", step.current_token)
                col3.metric("Acción", step.action.split()[1] if len(step.action.split()) > 1
                            else step.action)

                st.markdown(f"**Pila:** `{' '.join(step.stack)}`")
                st.markdown(f"**Entrada:** `{' '.join(step.remaining_input)}`")
                if step.production != "—":
                    st.markdown(f"**Producción:** `{step.production}`")
                st.info(step.explanation)

    # ─── Pseudocódigo ─────────────────────────────
    with st.expander("💻 Pseudocódigo del Algoritmo de Pila"):
        st.code("""
# ─── Algoritmo LL(1) con Pila Explícita ─────────
#
# stack: lista donde el tope está al final (stack[-1])
# tokens: lista de tokens incluyendo '$' al final

stack = ['$', start_symbol]     # Inicializar pila
ip = 0                           # Puntero de entrada

while stack:
    top = stack[-1]              # Peek del tope
    a   = tokens[ip].kind        # Token actual

    # ── ACEPTAR ────────────────────────────────
    if top == '$' and a == '$':
        ACEPTAR  # ✅

    # ── MATCH (terminal == token) ───────────────
    elif top es terminal and top == a:
        stack.pop()              # Eliminar de pila
        ip += 1                  # Avanzar entrada

    # ── EXPANDIR (no terminal) ──────────────────
    elif top es no_terminal:
        prod = tabla[top][a]     # Consultar M[NT][T]

        if prod is None:
            ERROR(top, a)        # ❌

        stack.pop()
        for sym in reversed(prod.rhs):   # Push inverso
            if sym != ε:
                stack.append(sym)

    # ── ERROR ───────────────────────────────────
    else:
        ERROR(top, a)            # ❌
        """, language="python")
