"""Página: Simulador de Parsing LL(1)."""
import streamlit as st
from app.parser.validators import validate_path

SAMPLE_PATHS = [
    r"C:\Users\mateo\archivo.txt",
    r"D:\Docs\tesis.pdf",
    r"E:\Music\song.mp3",
    r"A:\Proyecto-1\Docs.v2\main.py",
    r"C:\file.txt",
    r"Z:\archivo.txt",
    r"C:\\bad",
    r"C:\--folder\file.txt",
    r"C:\folder\bad__file.txt",
]


def render() -> None:
    st.markdown('<div class="section-title">🔬 Simulador de Parsing LL(1)</div>',
                unsafe_allow_html=True)

    academic_mode = st.checkbox("📚 Modo Explicación Académica", value=True)

    st.divider()

    col1, col2 = st.columns([3, 1])
    with col1:
        path_input = st.text_input(
            "Ingresa una ruta Windows:",
            value=r"C:\Users\mateo\archivo.txt",
            placeholder=r"C:\carpeta\archivo.ext",
        )
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        selected_sample = st.selectbox("Ejemplos:", ["— seleccionar —"] + SAMPLE_PATHS,
                                       label_visibility="collapsed")

    if selected_sample != "— seleccionar —":
        path_input = selected_sample

    if not path_input.strip():
        st.info("Ingresa una ruta para comenzar el análisis.")
        return

    # ─── Validar ──────────────────────────────────
    result = validate_path(path_input)

    # ─── Resultado ────────────────────────────────
    if result.is_valid:
        st.markdown(f'<span class="badge-valid">✅ CADENA ACEPTADA</span>',
                    unsafe_allow_html=True)
    else:
        st.markdown(f'<span class="badge-invalid">❌ CADENA RECHAZADA</span>',
                    unsafe_allow_html=True)

    st.markdown(f"**Ruta analizada:** `{path_input}`")
    st.divider()

    # ─── Tokens ───────────────────────────────────
    if result.lex_error:
        st.error(f"**Error Léxico:**\n\n{result.lex_error}")
        if academic_mode:
            st.info("""
**¿Qué significa un Error Léxico?**
El analizador léxico (lexer) no pudo convertir la cadena en tokens válidos.
Esto ocurre antes del parsing — la cadena no puede ni siquiera tokenizarse.
Causas comunes: letra de unidad inválida, carpeta demasiado corta, extensión muy larga.
            """)
        return

    if result.tokens:
        with st.expander("🔤 Tokens Generados por el Lexer", expanded=True):
            token_cols = st.columns(min(len(result.tokens), 6))
            for i, tok in enumerate(result.tokens):
                col = token_cols[i % len(token_cols)]
                col.markdown(
                    f'<div style="background:#1a1f2e;border:1px solid #2d3748;'
                    f'border-radius:6px;padding:8px;text-align:center;margin:2px">'
                    f'<div style="color:#4a9eff;font-size:11px">{tok.kind}</div>'
                    f'<div style="color:#f1f5f9;font-weight:bold">{tok.value!r}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

        if academic_mode:
            st.info("""
**Análisis Léxico:**
El lexer segmentó la ruta en tokens. Cada token tiene un **tipo** (KIND)
y un **valor** (VALUE). El parser LL(1) trabaja con los tipos de token,
no con los valores literales.
            """)

    # ─── Simulador paso a paso ────────────────────
    if result.parse_result:
        pr = result.parse_result

        if not result.is_valid and pr.error_message:
            st.error(f"""
**ERROR SINTÁCTICO:**

{pr.error_message}

**Posición:** {pr.error_position}
            """)

            if academic_mode:
                st.warning("""
**¿Qué hace el parser ante un error?**
El parser esperaba un símbolo específico (según la tabla LL(1))
pero encontró un token diferente. El algoritmo no puede continuar
y reporta el error con el símbolo esperado y el símbolo recibido.
                """)

    # ─── Token / Token info ───────────────────────
    if result.tokens and len(result.tokens) > 1:
        st.divider()
        st.markdown("### 🔍 Análisis Token por Token")
        for tok in result.tokens[:-1]:  # Excluir EOF
            color = {
                "DRIVE": "#fbbf24",
                "BACKSLASH": "#94a3b8",
                "FOLDER": "#34d399",
                "FILENAME": "#60a5fa",
                "DOT": "#a78bfa",
                "EXT": "#f472b6",
            }.get(tok.kind, "#e2e8f0")
            st.markdown(
                f'<span style="background:#1e293b;color:{color};'
                f'padding:3px 10px;border-radius:12px;margin:3px;'
                f'display:inline-block;font-size:13px">'
                f'<b>{tok.kind}</b>: {tok.value!r}</span>',
                unsafe_allow_html=True,
            )
