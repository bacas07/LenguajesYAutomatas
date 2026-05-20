"""Página: Teoría GIC."""
import streamlit as st


def render() -> None:
    st.markdown('<div class="section-title">📚 Teoría de Gramáticas Independientes del Contexto</div>',
                unsafe_allow_html=True)

    tab1, tab2, tab3, tab4 = st.tabs([
        "Definición GIC", "¿Qué es LL(1)?", "Algoritmo LL(1)", "Pseudocódigo"
    ])

    with tab1:
        st.markdown("### Gramática Independiente del Contexto (GIC)")
        st.markdown("""
Una **Gramática Independiente del Contexto** es una cuádrupla formal:

$$G = (V, \\Sigma, S, P)$$

Donde:
- $V$ = Conjunto finito de **No Terminales** (variables)
- $\\Sigma$ = Conjunto finito de **Terminales** (alfabeto), $V \\cap \\Sigma = \\emptyset$
- $S \\in V$ = **Símbolo inicial** (start symbol)
- $P$ = Conjunto finito de **Producciones** de la forma $A \\rightarrow \\alpha$, donde $A \\in V$ y $\\alpha \\in (V \\cup \\Sigma)^*$
        """)

        st.markdown("### Forma Normal de las Producciones")
        st.markdown("""
Cada producción tiene la forma:

$$A \\rightarrow \\alpha$$

Donde $A$ es un **No Terminal** y $\\alpha$ es una cadena de terminales y/o no terminales
(incluyendo $\\varepsilon$, la cadena vacía).
        """)

        with st.expander("📖 Derivaciones"):
            st.markdown("""
**Derivación Directa** ($\\Rightarrow$):
Si $A \\rightarrow \\gamma \\in P$ y $\\alpha A \\beta$ es una forma sentencial, entonces:
$$\\alpha A \\beta \\Rightarrow \\alpha \\gamma \\beta$$

**Lenguaje generado** por G:
$$L(G) = \\{ w \\in \\Sigma^* \\mid S \\overset{*}{\\Rightarrow} w \\}$$
            """)

        with st.expander("📖 Tipos de Derivaciones"):
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("""
**Derivación Izquierda** ($\\overset{lm}{\\Rightarrow}$):
En cada paso se expande el **no terminal más a la izquierda**.

Ejemplo:
```
S ⇒ DRIVE PATH FILE
  ⇒ C:\ PATH FILE
  ⇒ C:\ \FOLDER PATH' FILE
  ⇒ ...
```
                """)
            with col2:
                st.markdown("""
**Derivación Derecha** ($\\overset{rm}{\\Rightarrow}$):
En cada paso se expande el **no terminal más a la derecha**.

Ejemplo:
```
S ⇒ DRIVE PATH FILE
  ⇒ DRIVE PATH FILENAME.EXT
  ⇒ ...
```
                """)

    with tab2:
        st.markdown("### ¿Qué significa LL(1)?")

        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("#### Primera **L**")
            st.info("**Left to Right**\n\nLee la entrada de **izquierda a derecha**.")
        with col2:
            st.markdown("#### Segunda **L**")
            st.info("**Leftmost Derivation**\n\nExpande siempre el **no terminal más a la izquierda**.")
        with col3:
            st.markdown("#### **(1)**")
            st.info("**1 token de lookahead**\n\nDecide qué producción aplicar mirando **1 solo token** de la entrada.")

        st.divider()
        st.markdown("### Parser Descendente Predictivo")
        st.markdown("""
Un **parser descendente** construye el árbol de análisis sintáctico **de la raíz hacia las hojas**.

El parser **predictivo** puede determinar, sin ambigüedad, qué producción aplicar
consultando únicamente el **token actual** (1 símbolo de lookahead).

Esto es posible cuando la gramática satisface:
1. No tiene **recursión izquierda**
2. No tiene **ambigüedad**
3. Para cada par (No Terminal, Terminal), hay **a lo sumo una producción** en la tabla LL(1)

### Uso de la Pila (Stack)

El parser LL(1) usa una **pila explícita** para rastrear los símbolos pendientes:

```
PILA INICIAL:   [S, $]        (top = S)
ENTRADA:        C:\\Users\\a.txt$

Paso 1: top=S, tok=DRIVE  → M[S][DRIVE] = S → DRIVE PATH FILE
         pop S, push FILE, PATH, DRIVE
         PILA: [DRIVE, PATH, FILE, $]

Paso 2: top=DRIVE, tok=DRIVE  → MATCH
         pop DRIVE, avanzar entrada
         PILA: [PATH, FILE, $]
...
```
        """)

    with tab3:
        st.markdown("### Algoritmo LL(1) Formal")
        st.markdown("""
**Precondiciones:**
- Gramática $G$ sin recursión izquierda y sin ambigüedad
- Tabla de parsing $M[A][a]$ construida
- Cadena de entrada $w$ con marcador $\\$$

**Algoritmo:**
```
Inicializar:
  pila ← [$, S]    // S = símbolo inicial, $ = EOF
  ip   ← 0         // índice del token actual en w$

Repetir:
  X ← tope(pila)
  a ← token_actual(w$, ip)

  Si X == a == $:
    ACEPTAR  ← cadena reconocida

  Si X es terminal:
    Si X == a:
      pop(pila)
      ip ← ip + 1   // avanzar entrada
    Si no:
      ERROR("Se esperaba X, se recibió a")

  Si X es no terminal:
    Si M[X][a] = X → Y₁Y₂...Yₖ:
      pop(pila)
      push(Yₖ, ..., Y₂, Y₁)  // orden inverso
    Si no:
      ERROR("No hay producción para M[X][a]")
```
        """)

    with tab4:
        st.markdown("### Pseudocódigo del Parser LL(1)")
        st.markdown('<div class="academic-box">', unsafe_allow_html=True)
        st.code("""
# ─── Algoritmo LL(1) con Pila ───────────────────────
# Entrada: tokens[]  (incluyendo EOF '$')
# Tabla:   M[NT][T] → Producción

def ll1_parse(tokens, grammar, M):
    stack = ['$', grammar.start_symbol]   # tope a la derecha
    ip = 0                                # puntero de entrada

    while stack:
        top = stack[-1]          # peek del tope
        a   = tokens[ip].kind    # token actual

        if top == '$' and a == '$':
            return ACEPTAR       # ✅

        if top == a:             # terminal == token
            stack.pop()          # Match
            ip += 1              # avanzar

        elif es_no_terminal(top):
            prod = M[top][a]     # consultar tabla

            if prod is None:
                raise SyntaxError(top, a)

            stack.pop()
            for sym in reversed(prod.rhs):
                if sym != ε:
                    stack.append(sym)

        else:
            raise SyntaxError(top, a)   # ❌
        """, language="python")
        st.markdown('</div>', unsafe_allow_html=True)
