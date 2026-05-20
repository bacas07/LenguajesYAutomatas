"""Página: Validador de Cadenas en Tiempo Real — análisis completo."""
import streamlit as st
import pandas as pd
from app.parser.validators import validate_path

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
    r"C:\folder\file.toolong",
]


def render() -> None:
    st.markdown(
        '<div class="section-title">⚡ Validador en Tiempo Real</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        "Escribe cualquier ruta Windows y obtén el **análisis LL(1) completo** al instante."
    )

    if "validador_history" not in st.session_state:
        st.session_state.validador_history = []

    # ── Input principal ────────────────────────────────────────────────────
    col_input, col_clear = st.columns([6, 1])
    with col_input:
        path = st.text_input(
            "Cadena a analizar",
            placeholder=r"Ej: C:\carpeta\archivo.txt",
            label_visibility="collapsed",
            key="rt_input",
        )
    with col_clear:
        if st.button("Limpiar historial", use_container_width=True):
            st.session_state.validador_history = []
            st.rerun()

    # ── Ejemplos rápidos ───────────────────────────────────────────────────
    with st.expander("📋 Ejemplos rápidos"):
        cols = st.columns(5)
        for i, ex in enumerate(_EXAMPLES):
            if cols[i % 5].button(ex, key=f"ex_{i}", use_container_width=True):
                st.session_state["rt_input"] = ex
                st.rerun()

    if not path or not path.strip():
        st.info("💡 Comienza a escribir una ruta para ver el análisis completo.")
        _render_history()
        return

    path = path.strip()
    result = validate_path(path)

    # Historial
    hist = st.session_state.validador_history
    if not hist or hist[0]["path"] != path:
        hist.insert(0, {"path": path, "valid": result.is_valid})
        st.session_state.validador_history = hist[:20]

    # ── Banner de resultado ────────────────────────────────────────────────
    st.markdown("---")
    if result.is_valid:
        st.markdown(
            f'<div style="background:#052e16;border:2px solid #16a34a;border-radius:12px;'
            f'padding:18px 24px;display:flex;align-items:center;gap:16px">'
            f'<span style="font-size:2.2rem">✅</span>'
            f'<div><div style="color:#4ade80;font-size:1.3rem;font-weight:700">CADENA ACEPTADA</div>'
            f'<div style="color:#86efac;font-family:monospace">{path}</div></div></div>',
            unsafe_allow_html=True,
        )
    else:
        error_msg = result.lex_error or result.parse_error or "Error desconocido"
        st.markdown(
            f'<div style="background:#450a0a;border:2px solid #dc2626;border-radius:12px;'
            f'padding:18px 24px">'
            f'<div style="display:flex;align-items:center;gap:16px;margin-bottom:10px">'
            f'<span style="font-size:2.2rem">❌</span>'
            f'<div><div style="color:#f87171;font-size:1.3rem;font-weight:700">CADENA RECHAZADA</div>'
            f'<div style="color:#fca5a5;font-family:monospace">{path}</div></div></div>'
            f'<div style="background:#7f1d1d;border-radius:6px;padding:10px 14px;'
            f'color:#fecaca;font-size:0.9rem"><strong>Motivo:</strong> {error_msg}</div></div>',
            unsafe_allow_html=True,
        )

    # Error léxico: no hay más análisis posible
    if result.lex_error:
        _render_history()
        return

    # ── Tabs del análisis completo ─────────────────────────────────────────
    tabs = st.tabs([
        "🔤 Tokens",
        "📐 Gramática GIC",
        "📦 Pila LL(1)",
        "🌿 Derivaciones",
        "🌳 Árbol Sintáctico",
    ])

    # ── Tab 1: Tokens ──────────────────────────────────────────────────────
    with tabs[0]:
        st.markdown("#### Secuencia de Tokens — Análisis Léxico")
        if result.tokens:
            html = '<div style="display:flex;flex-wrap:wrap;gap:8px;margin:12px 0">'
            for tok in result.tokens:
                color = _TOKEN_COLORS.get(tok.kind, "#e2e8f0")
                html += (
                    f'<div style="background:#1a1f2e;border:2px solid {color};'
                    f'border-radius:8px;padding:10px 14px;text-align:center;min-width:90px">'
                    f'<div style="color:{color};font-size:10px;font-weight:700;'
                    f'letter-spacing:1px">{tok.kind}</div>'
                    f'<div style="color:#f1f5f9;font-family:monospace;font-size:14px;'
                    f'font-weight:600">{tok.value!r}</div>'
                    f'<div style="color:#64748b;font-size:10px">pos {tok.position}</div>'
                    f'</div>'
                )
            html += "</div>"
            st.markdown(html, unsafe_allow_html=True)

    # ── Tab 2: Gramática GIC ───────────────────────────────────────────────
    with tabs[1]:
        from app.parser.grammar import build_ll1_grammar
        grammar = build_ll1_grammar()

        st.markdown("#### Gramática LL(1) completa — G = (V, Σ, S, P)")
        for prod in grammar.productions:
            rhs = " ".join(prod.rhs) if prod.rhs else "ε"
            st.markdown(
                f'<div style="background:#1a1f2e;border-left:3px solid #4a9eff;'
                f'padding:6px 14px;margin:3px 0;font-family:monospace;color:#e2e8f0">'
                f'<span style="color:#4a9eff;font-weight:700">{prod.lhs}</span>'
                f' → <span style="color:#fbbf24">{rhs}</span></div>',
                unsafe_allow_html=True,
            )

        if result.is_valid and result.parse_result:
            st.markdown("---")
            st.markdown("#### Producciones aplicadas para esta cadena")
            for i, p in enumerate(result.parse_result.applied_productions, 1):
                rhs = " ".join(p.rhs) if p.rhs else "ε"
                st.markdown(
                    f'<div style="background:#0f172a;border-left:3px solid #34d399;'
                    f'padding:6px 14px;margin:3px 0;font-family:monospace;color:#e2e8f0">'
                    f'<span style="color:#94a3b8">({i})</span> '
                    f'<span style="color:#34d399;font-weight:700">{p.lhs}</span>'
                    f' → <span style="color:#fbbf24">{rhs}</span></div>',
                    unsafe_allow_html=True,
                )

            st.markdown("---")
            st.markdown("#### Tabla de Parsing LL(1)")
            from app.parser.ll1 import build_parse_table
            pt_result = build_parse_table(grammar)
            table = pt_result.table
            terminals = sorted({t for row in table.values() for t in row})
            rows_t = []
            for nt in grammar.non_terminals:
                row = {"NT": nt}
                for t in terminals:
                    prod = table.get(nt, {}).get(t)
                    row[t] = (f"{prod.lhs}→{''.join(prod.rhs) if prod.rhs else 'ε'}"
                              if prod else "—")
                rows_t.append(row)
            st.dataframe(
                pd.DataFrame(rows_t).set_index("NT"),
                use_container_width=True,
            )

    # ── Tab 3: Pila LL(1) ─────────────────────────────────────────────────
    with tabs[2]:
        st.markdown("#### Traza de la Pila — Algoritmo LL(1)")
        if result.parse_result and result.parse_result.steps:
            rows_s = []
            for step in result.parse_result.steps:
                rows_s.append({
                    "Paso":             step.step,
                    "Pila (top→)":      " ".join(step.stack),
                    "Entrada Restante": " ".join(step.remaining_input),
                    "Token Actual":     step.current_token,
                    "Producción":       step.production or "—",
                    "Acción":           step.action,
                    "Explicación":      step.explanation,
                })
            df_s = pd.DataFrame(rows_s)

            def _color_action(val):
                if "Aceptar" in str(val):
                    return "background:#052e16;color:#4ade80;font-weight:bold"
                if "Error" in str(val):
                    return "background:#450a0a;color:#f87171;font-weight:bold"
                if "Match" in str(val):
                    return "background:#172554;color:#93c5fd"
                if "Expandir" in str(val):
                    return "background:#1c1917;color:#fcd34d"
                return ""

            st.dataframe(
                df_s.style.applymap(_color_action, subset=["Acción"]),
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("Traza no disponible (cadena rechazada léxicamente).")

    # ── Tab 4: Derivaciones ────────────────────────────────────────────────
    with tabs[3]:
        if result.is_valid:
            col_l, col_r = st.columns(2)
            with col_l:
                st.markdown("#### ⇒ Derivación Izquierda")
                if result.leftmost_derivation:
                    for step in result.leftmost_derivation:
                        sf = " ".join(step.sentential_form)
                        label = (f'<span style="color:#64748b;font-size:11px">'
                                 f'[{step.production_applied}]</span>'
                                 if step.production_applied and step.step > 0 else "")
                        arrow = "S" if step.step == 0 else "⇒"
                        st.markdown(
                            f'<div style="font-family:monospace;padding:3px 8px;color:#e2e8f0">'
                            f'{arrow} <span style="color:#fbbf24">{sf}</span> {label}</div>',
                            unsafe_allow_html=True,
                        )
            with col_r:
                st.markdown("#### ⇒ Derivación Derecha")
                if result.rightmost_derivation:
                    for step in result.rightmost_derivation:
                        sf = " ".join(step.sentential_form)
                        label = (f'<span style="color:#64748b;font-size:11px">'
                                 f'[{step.production_applied}]</span>'
                                 if step.production_applied and step.step > 0 else "")
                        arrow = "S" if step.step == 0 else "⇒"
                        st.markdown(
                            f'<div style="font-family:monospace;padding:3px 8px;color:#e2e8f0">'
                            f'{arrow} <span style="color:#a78bfa">{sf}</span> {label}</div>',
                            unsafe_allow_html=True,
                        )
        else:
            st.info("Las derivaciones solo se muestran para cadenas válidas.")

    # ── Tab 5: Árbol Sintáctico ────────────────────────────────────────────
    with tabs[4]:
        if result.is_valid and result.syntax_tree:
            tab_gv, tab_nx = st.tabs(["Graphviz", "NetworkX"])
            with tab_gv:
                st.caption("🟢 No Terminales   🔵 Terminales")
                try:
                    st.graphviz_chart(result.syntax_tree.to_graphviz().source)
                except Exception as e:
                    st.warning(f"Graphviz: {e}")
            with tab_nx:
                try:
                    import networkx as nx
                    import matplotlib
                    matplotlib.use("Agg")
                    import matplotlib.pyplot as plt
                    G = result.syntax_tree.to_networkx()
                    if G.number_of_nodes() > 0:
                        fig, ax = plt.subplots(figsize=(12, 6))
                        fig.patch.set_facecolor("#0e1117")
                        ax.set_facecolor("#0e1117")
                        pos = nx.nx_agraph.graphviz_layout(G, prog="dot")
                        labels = nx.get_node_attributes(G, "label")
                        node_types = nx.get_node_attributes(G, "node_type")
                        colors = [
                            "#1d4ed8" if node_types.get(n) == "terminal" else "#15803d"
                            for n in G.nodes()
                        ]
                        nx.draw(G, pos, ax=ax, labels=labels, node_color=colors,
                                font_color="white", font_size=9, node_size=1200,
                                edge_color="#4b5563", arrows=True, arrowsize=12)
                        st.pyplot(fig)
                        plt.close(fig)
                except Exception as e:
                    st.warning(f"NetworkX: {e}")
        else:
            st.info("El árbol solo se genera para cadenas válidas.")

    _render_history()


def _render_history() -> None:
    hist = st.session_state.get("validador_history", [])
    if not hist:
        return
    st.markdown("---")
    st.markdown("#### 🕑 Historial de esta sesión")
    rows_html = ""
    for entry in hist:
        bg  = "#052e16" if entry["valid"] else "#450a0a"
        col = "#4ade80" if entry["valid"] else "#f87171"
        txt = "✅ VÁLIDA" if entry["valid"] else "❌ INVÁLIDA"
        rows_html += (
            f'<tr><td style="padding:8px 12px;font-family:monospace;color:#e2e8f0">'
            f'{entry["path"]}</td>'
            f'<td style="padding:8px 12px;text-align:center">'
            f'<span style="background:{bg};color:{col};border-radius:12px;'
            f'padding:3px 10px;font-weight:700;font-size:12px">{txt}</span></td></tr>'
        )
    st.markdown(
        f'<table style="width:100%;border-collapse:collapse;background:#111827;'
        f'border-radius:8px;overflow:hidden">'
        f'<thead><tr>'
        f'<th style="background:#1e3a5f;color:#93c5fd;padding:10px 12px;text-align:left">Ruta</th>'
        f'<th style="background:#1e3a5f;color:#93c5fd;padding:10px 12px;'
        f'text-align:center;width:140px">Resultado</th>'
        f'</tr></thead><tbody>{rows_html}</tbody></table>',
        unsafe_allow_html=True,
    )

