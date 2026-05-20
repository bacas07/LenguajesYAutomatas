"""Página: Documentación Técnica."""
import streamlit as st


def render() -> None:
    st.markdown('<div class="section-title">📖 Documentación Técnica</div>',
                unsafe_allow_html=True)

    tab1, tab2, tab3, tab4 = st.tabs([
        "Arquitectura", "Módulos", "Docker", "Referencias"
    ])

    with tab1:
        st.markdown("### Arquitectura del Sistema")
        st.code("""
project/
├── docker-compose.yml      # Orquestación de contenedores
├── Dockerfile              # Imagen Docker con Python 3.12
├── requirements.txt        # Dependencias Python
├── .env                    # Variables de entorno
│
├── app/
│   ├── main.py             # Punto de entrada Streamlit
│   │
│   ├── parser/             # Núcleo del analizador sintáctico
│   │   ├── grammar/        # Definición formal GIC
│   │   │   └── grammar_definition.py
│   │   ├── lexer/          # Tokenizador léxico
│   │   │   └── lexer.py
│   │   ├── ll1/            # FIRST, FOLLOW, Tabla LL(1)
│   │   │   ├── first_follow.py
│   │   │   └── parse_table.py
│   │   ├── stack/          # Máquina de pila LL(1)
│   │   │   └── stack_machine.py
│   │   ├── derivations/    # Derivaciones izq/der
│   │   │   └── derivations.py
│   │   ├── syntax_tree/    # Árbol sintáctico
│   │   │   └── syntax_tree.py
│   │   └── validators/     # Validación de alto nivel
│   │       └── validators.py
│   │
│   ├── ui/
│   │   └── pages/          # Páginas de la interfaz Streamlit
│   │
│   └── tests/              # Tests unitarios pytest
│
└── docs/                   # Documentación adicional
        """, language="text")

        st.markdown("### Flujo del Sistema")
        st.code("""
Entrada: "C:\\Users\\mateo\\archivo.txt"
         │
         ▼
    ┌──────────┐
    │  LEXER   │  tokenize(path) → [DRIVE, BACKSLASH, FOLDER, ...]
    └────┬─────┘
         │
         ▼
    ┌──────────┐
    │  PARSER  │  parse(tokens, grammar, table)
    │  LL(1)   │  → aplica producciones con pila
    └────┬─────┘
         │ applied_productions[]
         │
    ┌────┴──────────────────┐
    │                       │
    ▼                       ▼
Derivaciones           Árbol Sintáctico
(izq / der)           (graphviz / nx)
        """, language="text")

    with tab2:
        st.markdown("### Módulos Principales")

        modules = {
            "grammar_definition.py": {
                "descripción": "Define la GIC formal G=(V,Σ,S,P)",
                "clases": ["Grammar", "Production"],
                "funciones": ["build_original_grammar()", "build_ll1_grammar()"],
            },
            "lexer.py": {
                "descripción": "Tokenizador léxico para rutas Windows",
                "clases": ["Token", "LexerError"],
                "funciones": ["tokenize(path)"],
            },
            "first_follow.py": {
                "descripción": "Cálculo automático de conjuntos FIRST y FOLLOW",
                "clases": [],
                "funciones": ["compute_first(grammar)", "compute_follow(grammar, first)"],
            },
            "parse_table.py": {
                "descripción": "Construcción automática de la tabla LL(1)",
                "clases": ["ParseTableResult"],
                "funciones": ["build_parse_table(grammar)"],
            },
            "stack_machine.py": {
                "descripción": "Algoritmo LL(1) con pila explícita",
                "clases": ["StackStep", "ParseResult", "SyntaxError_"],
                "funciones": ["parse(tokens, grammar, table)"],
            },
            "derivations.py": {
                "descripción": "Generación de derivaciones izquierda y derecha",
                "clases": ["DerivationStep"],
                "funciones": ["build_leftmost_derivation()", "build_rightmost_derivation()"],
            },
            "syntax_tree.py": {
                "descripción": "Construcción y visualización del árbol sintáctico",
                "clases": ["SyntaxTree", "TreeNode"],
                "funciones": ["to_graphviz()", "to_networkx()"],
            },
            "validators.py": {
                "descripción": "Pipeline de validación de alto nivel",
                "clases": ["ValidationResult"],
                "funciones": ["validate_path(path)"],
            },
        }

        for mod, info in modules.items():
            with st.expander(f"📄 `{mod}`"):
                st.markdown(f"**Descripción:** {info['descripción']}")
                if info["clases"]:
                    st.markdown(f"**Clases:** {', '.join([f'`{c}`' for c in info['clases']])}")
                if info["funciones"]:
                    st.markdown(f"**Funciones:** {', '.join([f'`{f}`' for f in info['funciones']])}")

    with tab3:
        st.markdown("### Docker")
        st.code("""
# Ejecutar el proyecto completo:
docker compose up --build -d

# Ver logs:
docker compose logs -f

# Detener:
docker compose down

# Acceder a la UI:
http://localhost:8501
        """, language="bash")

        st.markdown("#### Dockerfile")
        st.code("""
FROM python:3.12-slim

RUN apt-get update && apt-get install -y graphviz graphviz-dev pkg-config gcc

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
EXPOSE 8501

HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health || exit 1
CMD ["streamlit", "run", "app/main.py", ...]
        """, language="dockerfile")

    with tab4:
        st.markdown("### Referencias Académicas")
        st.markdown("""
1. **Aho, Lam, Sethi, Ullman** — *Compilers: Principles, Techniques, and Tools* (Dragon Book, 2nd Ed.)
2. **Sipser, M.** — *Introduction to the Theory of Computation* (3rd Ed.)
3. **Hopcroft, Motwani, Ullman** — *Introduction to Automata Theory, Languages, and Computation*
4. **Grune, Jacobs** — *Parsing Techniques: A Practical Guide*
5. **Lark Documentation** — https://lark-parser.readthedocs.io/

---

### Stack Tecnológico

| Componente | Tecnología | Versión |
|------------|------------|---------|
| Lenguaje | Python | 3.12 |
| UI | Streamlit | 1.35 |
| Árboles | Graphviz | 0.20 |
| Grafos | NetworkX | 3.3 |
| Visualización | Matplotlib | 3.9 |
| Tests | pytest | 8.2 |
| Contenedor | Docker | 24+ |
        """)
