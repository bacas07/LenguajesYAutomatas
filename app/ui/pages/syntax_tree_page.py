"""Página: Árbol Sintáctico."""
import streamlit as st
from app.parser.validators import validate_path


def render() -> None:
    st.markdown('<div class="section-title">🌳 Árbol Sintáctico</div>',
                unsafe_allow_html=True)

    path_input = st.text_input(
        "Ruta para visualizar árbol:",
        value=r"C:\Users\mateo\archivo.txt",
    )

    if not path_input.strip():
        return

    result = validate_path(path_input)

    if result.lex_error:
        st.error(f"Error Léxico: {result.lex_error}")
        return

    if not result.is_valid:
        st.error(f"Cadena inválida — no se puede construir el árbol.\n{result.parse_error}")
        return

    st.success("✅ Árbol sintáctico generado")

    if result.syntax_tree is None:
        st.warning("Árbol no disponible.")
        return

    tab1, tab2, tab3 = st.tabs(["Árbol Visual (Graphviz)", "Grafo NetworkX", "Teoría"])

    with tab1:
        st.markdown("### Árbol Sintáctico — Graphviz")
        st.markdown("""
> 🟢 Nodos verdes = **No Terminales** (variables)
> 🔵 Nodos azules = **Terminales** (tokens)
        """)

        try:
            dot = result.syntax_tree.to_graphviz()
            st.graphviz_chart(dot.source)
        except Exception as e:
            st.warning(f"No se pudo renderizar el árbol Graphviz: {e}")

    with tab2:
        st.markdown("### Árbol Sintáctico — NetworkX + Matplotlib")

        try:
            import networkx as nx
            import matplotlib.pyplot as plt
            import matplotlib.patches as mpatches

            G = result.syntax_tree.to_networkx()

            if G.number_of_nodes() == 0:
                st.info("Grafo vacío.")
            else:
                fig, ax = plt.subplots(1, 1, figsize=(14, 8))
                fig.patch.set_facecolor("#0e1117")
                ax.set_facecolor("#0e1117")

                # Layout jerárquico
                try:
                    pos = nx.nx_agraph.graphviz_layout(G, prog="dot")
                except Exception:
                    pos = nx.spring_layout(G, seed=42)

                labels = nx.get_node_attributes(G, "label")
                is_terminal = nx.get_node_attributes(G, "is_terminal")

                terminal_nodes = [n for n, t in is_terminal.items() if t]
                nt_nodes = [n for n, t in is_terminal.items() if not t]

                nx.draw_networkx_nodes(G, pos, nodelist=nt_nodes,
                                       node_color="#14532d", node_size=1800, ax=ax)
                nx.draw_networkx_nodes(G, pos, nodelist=terminal_nodes,
                                       node_color="#1e3a5f", node_size=1800, ax=ax)
                nx.draw_networkx_edges(G, pos, edge_color="#4a9eff",
                                       arrows=True, arrowsize=15, ax=ax)
                nx.draw_networkx_labels(G, pos, labels=labels,
                                        font_color="white", font_size=9, ax=ax)

                nt_patch = mpatches.Patch(color="#14532d", label="No Terminal")
                t_patch = mpatches.Patch(color="#1e3a5f", label="Terminal")
                ax.legend(handles=[nt_patch, t_patch], loc="upper right",
                          facecolor="#1f2937", labelcolor="white")
                ax.axis("off")

                st.pyplot(fig)
                plt.close(fig)

        except Exception as e:
            st.warning(f"No se pudo renderizar el árbol NetworkX: {e}")

    with tab3:
        st.markdown("### Teoría: Árbol Sintáctico")
        st.markdown("""
#### Árbol de Derivación (Parse Tree)

El **árbol de derivación** (o árbol sintáctico) es una representación gráfica
del proceso de derivación de una cadena a partir del símbolo inicial.

**Propiedades:**
- La **raíz** es el símbolo inicial $S$
- Los **nodos internos** son No Terminales
- Las **hojas** son Terminales (tokens de la cadena)
- Los hijos de un nodo $A$ representan el lado derecho de la producción $A \\rightarrow \\alpha$
- Leyendo las hojas de izquierda a derecha se obtiene la cadena original

#### Relación con el Parser LL(1)

El parser LL(1) construye el árbol de forma **descendente**:
- Comienza desde la raíz ($S$)
- En cada expansión agrega los hijos del nodo actual
- El orden de expansión sigue la **derivación izquierda**

#### Árbol Sintáctico para esta Gramática

```
              S
         ╱────┼────╲
       DRIVE  PATH  FILE
        │      │    ╱│╲
       C:\\   ╱│╲  FN . EXT
           ╱  │  ╲
        \\  FLD  PATH'
            │     │
          Users   ...
```
        """)

        if result.parse_result and result.parse_result.applied_productions:
            st.markdown("#### Producciones Aplicadas en Este Árbol")
            for i, prod in enumerate(result.parse_result.applied_productions):
                rhs = " ".join(prod.rhs) if prod.rhs else "ε"
                st.markdown(f"- **P{prod.index+1}:** `{prod.lhs} → {rhs}`")
