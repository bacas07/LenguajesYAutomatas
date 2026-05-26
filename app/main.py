"""
main.py
=======
Punto de entrada de la aplicación Streamlit.

Analizador Sintáctico Descendente Predictivo LL(1)
para rutas Windows — Proyecto Académico (13 páginas)
"""

import streamlit as st

st.set_page_config(
    page_title="LL(1) Parser — Rutas Windows",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# CSS global
st.markdown("""
<style>
    /* Fondo principal */
    .stApp { background-color: #0e1117; }

    /* Sidebar */
    [data-testid="stSidebar"] { background-color: #111827; }

    /* Títulos de sección */
    .section-title {
        font-size: 1.8rem;
        font-weight: 700;
        color: #4a9eff;
        border-bottom: 2px solid #4a9eff;
        padding-bottom: 8px;
        margin-bottom: 20px;
    }

    /* Código académico */
    .academic-box {
        background-color: #1a1f2e;
        border: 1px solid #2d3748;
        border-radius: 8px;
        padding: 16px;
        font-family: 'Courier New', monospace;
        color: #e2e8f0;
        margin: 10px 0;
    }

    /* Badge válido */
    .badge-valid {
        background: #064e3b;
        color: #6ee7b7;
        border: 1px solid #065f46;
        border-radius: 20px;
        padding: 4px 16px;
        font-weight: bold;
        display: inline-block;
    }

    /* Badge inválido */
    .badge-invalid {
        background: #450a0a;
        color: #fca5a5;
        border: 1px solid #7f1d1d;
        border-radius: 20px;
        padding: 4px 16px;
        font-weight: bold;
        display: inline-block;
    }

    /* Tabla custom */
    .parse-table th {
        background: #1e40af;
        color: white;
        padding: 8px 12px;
    }
    .parse-table td {
        padding: 6px 12px;
        border-bottom: 1px solid #1f2937;
    }
</style>
""", unsafe_allow_html=True)

# ─── Importar y renderizar páginas ───────────────
from app.ui.pages.home import render as render_home
from app.ui.pages.theory_gic import render as render_theory
from app.ui.pages.formal_grammar import render as render_formal
from app.ui.pages.ll1_grammar import render as render_ll1
from app.ui.pages.first_follow_page import render as render_ff
from app.ui.pages.parse_table_page import render as render_table
from app.ui.pages.simulator import render as render_simulator
from app.ui.pages.validador import render as render_validador
from app.ui.pages.nltk_analysis import render as render_nltk
from app.ui.pages.stack_evaluation import render as render_stack
from app.ui.pages.derivations_page import render as render_derivations
from app.ui.pages.syntax_tree_page import render as render_tree
from app.ui.pages.test_cases import render as render_tests
from app.ui.pages.documentation import render as render_docs

PAGES = {
    "🏠 Inicio": render_home,
    "📚 Teoría GIC": render_theory,
    "📐 Gramática Formal": render_formal,
    "⚙️ Gramática LL(1)": render_ll1,
    "∑ FIRST / FOLLOW": render_ff,
    "📊 Tabla LL(1)": render_table,
    "🔬 Simulador Parser": render_simulator,
    "⚡ Validador en Tiempo Real": render_validador,
    "� Análisis NLTK ChartParser": render_nltk,
    "�📦 Evaluación Pila": render_stack,
    "🌿 Derivaciones": render_derivations,
    "🌳 Árbol Sintáctico": render_tree,
    "✅ Casos de Prueba": render_tests,
    "📖 Documentación": render_docs,
}

# ─── Sidebar ─────────────────────────────────────
with st.sidebar:
    st.image(
        "https://upload.wikimedia.org/wikipedia/commons/thumb/c/c3/"
        "Python-logo-notext.svg/115px-Python-logo-notext.svg.png",
        width=60,
    )
    st.title("LL(1) Parser")
    st.caption("Analizador Sintáctico Descendente Predictivo")
    st.divider()

    selected = st.radio(
        "Navegación",
        list(PAGES.keys()),
        label_visibility="collapsed",
    )

    st.divider()
    st.caption("Lenguajes y Autómatas · 2025")
    st.caption("Teoría de Compiladores")

# ─── Renderizar página seleccionada ──────────────
PAGES[selected]()
