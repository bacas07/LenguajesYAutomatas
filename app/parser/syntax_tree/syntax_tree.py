"""
syntax_tree.py
==============
Construcción del Árbol Sintáctico a partir de las producciones aplicadas
por el parser LL(1).

El árbol se construye siguiendo las expansiones de la derivación izquierda:
  - La raíz es el símbolo inicial S
  - Cada producción A → α genera hijos para cada símbolo de α
  - Los terminales son hojas del árbol

Visualización:
  - graphviz: árbol como grafo dirigido
  - networkx: representación como grafo para análisis
"""

from dataclasses import dataclass, field
from typing import List, Optional
import graphviz
import networkx as nx
from app.parser.grammar import Grammar, Production
from app.parser.lexer import Token


@dataclass
class TreeNode:
    """Nodo del árbol sintáctico."""
    node_id: int
    symbol: str               # No terminal o terminal
    value: str = ""           # Valor léxico (solo para terminales)
    children: List["TreeNode"] = field(default_factory=list)
    is_terminal: bool = False

    def __repr__(self) -> str:
        return f"TreeNode({self.symbol!r}, id={self.node_id})"


class SyntaxTree:
    """
    Árbol sintáctico construido desde las producciones del parser LL(1).
    """

    def __init__(self) -> None:
        self.root: Optional[TreeNode] = None
        self._counter: int = 0

    def _new_id(self) -> int:
        self._counter += 1
        return self._counter

    def build(
        self,
        grammar: Grammar,
        applied_productions: List[Production],
        tokens: List[Token],
    ) -> None:
        """
        Construye el árbol desde la derivación izquierda.

        Usa una pila de nodos pendientes de expandir,
        espejando el algoritmo LL(1).
        """
        self.root = TreeNode(self._new_id(), grammar.start_symbol)

        # Pila de nodos aún no expandidos (fronteras de no terminales)
        node_stack: List[TreeNode] = [self.root]
        token_index = 0
        prod_index = 0

        while node_stack and prod_index <= len(applied_productions):
            node = node_stack.pop()

            if node.is_terminal:
                # Asignar valor léxico al terminal
                if token_index < len(tokens):
                    tok = tokens[token_index]
                    if tok.kind == node.symbol:
                        node.value = tok.value
                        token_index += 1
                continue

            # Es no terminal — buscar la próxima producción
            if prod_index >= len(applied_productions):
                break

            prod = applied_productions[prod_index]
            prod_index += 1

            # Crear nodos hijos
            child_nodes: List[TreeNode] = []
            for sym in prod.rhs:
                is_term = grammar.is_terminal(sym) or sym == "$"
                child = TreeNode(self._new_id(), sym, is_terminal=is_term)
                node.children.append(child)
                child_nodes.append(child)

            # Empujar hijos en orden inverso (para que el primero sea procesado next)
            for child in reversed(child_nodes):
                if not child.is_terminal:
                    node_stack.append(child)
                else:
                    # Terminales se llenan con tokens en orden
                    if token_index < len(tokens):
                        tok = tokens[token_index]
                        if tok.kind == child.symbol:
                            child.value = tok.value
                            token_index += 1

    def to_graphviz(self) -> graphviz.Digraph:
        """Genera un grafo Graphviz del árbol sintáctico."""
        dot = graphviz.Digraph(
            name="SyntaxTree",
            graph_attr={
                "rankdir": "TB",
                "bgcolor": "#0e1117",
                "fontname": "Helvetica",
            },
            node_attr={
                "fontname": "Helvetica",
                "fontsize": "12",
            },
            edge_attr={
                "color": "#4a9eff",
                "arrowsize": "0.7",
            },
        )

        if self.root is None:
            return dot

        self._add_nodes_graphviz(dot, self.root)
        return dot

    def _add_nodes_graphviz(
        self, dot: graphviz.Digraph, node: TreeNode
    ) -> None:
        """Agrega nodos y aristas al grafo recursivamente."""
        node_id = str(node.node_id)

        if node.is_terminal:
            label = f"{node.symbol}\\n{node.value!r}" if node.value else node.symbol
            dot.node(node_id, label=label,
                     shape="rectangle",
                     style="filled",
                     fillcolor="#1a3a5c",
                     fontcolor="#7dd3fc",
                     color="#4a9eff")
        else:
            dot.node(node_id, label=node.symbol,
                     shape="ellipse",
                     style="filled",
                     fillcolor="#1e3a1e",
                     fontcolor="#86efac",
                     color="#4ade80")

        for child in node.children:
            child_id = str(child.node_id)
            self._add_nodes_graphviz(dot, child)
            dot.edge(node_id, child_id)

    def to_networkx(self) -> nx.DiGraph:
        """Convierte el árbol a un grafo NetworkX."""
        G = nx.DiGraph()
        if self.root is None:
            return G
        self._add_networkx(G, self.root)
        return G

    def _add_networkx(self, G: nx.DiGraph, node: TreeNode) -> None:
        label = f"{node.symbol}"
        if node.value:
            label += f"\n({node.value})"
        G.add_node(node.node_id, label=label, is_terminal=node.is_terminal)
        for child in node.children:
            G.add_edge(node.node_id, child.node_id)
            self._add_networkx(G, child)
