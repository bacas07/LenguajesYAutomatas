"""Página de Inicio."""
import streamlit as st


def render() -> None:
    st.markdown('<div class="section-title">🔬 Analizador Sintáctico LL(1)</div>',
                unsafe_allow_html=True)
    st.markdown("### Rutas de Windows — Parser Descendente Predictivo")
    st.divider()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Tipo de Parser", "LL(1)")
    col2.metric("Lookahead", "1 token")
    col3.metric("Producciones", "6")
    col4.metric("No Terminales", "4")

    st.divider()

    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown("#### 🎯 Objetivo Académico")
        st.markdown("""
Este proyecto implementa un **Analizador Sintáctico Descendente Predictivo LL(1)**
para reconocer rutas de Windows mediante una **Gramática Independiente del Contexto (GIC)**.

El sistema demuestra formalmente:
- ✅ Construcción de GIC
- ✅ Transformación a gramática LL(1)
- ✅ Cálculo de conjuntos FIRST y FOLLOW
- ✅ Construcción automática de Tabla LL(1)
- ✅ Parsing descendente con pila
- ✅ Derivación izquierda y derecha
- ✅ Árbol sintáctico visual
- ✅ Manejo de errores sintácticos
        """)

    with col_b:
        st.markdown("#### 🗂️ Ejemplos de Rutas")
        st.markdown("**✅ Rutas Válidas:**")
        for ruta in [
            r"C:\Users\mateo\archivo.txt",
            r"D:\Docs\tesis.pdf",
            r"E:\Music\song.mp3",
            r"A:\Proyecto-1\Docs.v2\main.py",
        ]:
            st.code(ruta, language="text")

        st.markdown("**❌ Rutas Inválidas:**")
        for ruta in [
            r"Z:\archivo.txt   ← unidad no válida",
            r"C:\\bad          ← separador doble",
            r"C:\--folder\f.txt ← carpeta con --",
            r"C:\folder\bad__file.txt ← __ en archivo",
        ]:
            st.code(ruta, language="text")

    st.divider()
    st.markdown("#### 🏗️ Arquitectura del Sistema")
    st.markdown("""
```
Entrada (ruta)
    │
    ▼
┌─────────────┐
│   LEXER     │  Tokeniza la cadena → [DRIVE, BACKSLASH, FOLDER, ..., EXT, $]
└──────┬──────┘
       │ tokens
       ▼
┌─────────────┐
│  PARSER     │  Algoritmo LL(1) con pila
│  LL(1)      │  Consulta Tabla M[NT][T]
└──────┬──────┘
       │ producciones aplicadas
       ├──────────────┬──────────────┐
       ▼              ▼              ▼
┌──────────┐  ┌──────────┐  ┌──────────────┐
│Derivación│  │Derivación│  │Árbol Sint.   │
│Izquierda │  │ Derecha  │  │(graphviz)    │
└──────────┘  └──────────┘  └──────────────┘
```
    """)

    st.divider()
    st.info("""
💡 **Navega por el sidebar** para explorar cada componente académico del parser:
teoría GIC, gramática formal, conjuntos FIRST/FOLLOW, tabla LL(1), simulador,
evaluación con pila, derivaciones y árbol sintáctico.
    """)
