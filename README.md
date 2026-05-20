# 🔬 Analizador Sintáctico Descendente Predictivo LL(1)
## Reconocedor de Rutas Windows — Proyecto Académico

> **Asignatura:** Lenguajes y Autómatas / Teoría de Compiladores  
> **Tecnología:** Python 3.12 + Streamlit + Docker  
> **Parser:** Descendente Predictivo LL(1) con Pila Explícita

---

## 🎯 Objetivo Académico

Este proyecto implementa un **simulador académico completo** de compiladores que demuestra formalmente:

| # | Componente | Descripción |
|---|-----------|-------------|
| 1 | **GIC** | Gramática Independiente del Contexto G = (V, Σ, S, P) |
| 2 | **LL(1)** | Gramática transformada para parsing predictivo |
| 3 | **FIRST** | Cálculo automático de conjuntos FIRST |
| 4 | **FOLLOW** | Cálculo automático de conjuntos FOLLOW |
| 5 | **Tabla LL(1)** | Construcción automática de la tabla de parsing |
| 6 | **Stack Machine** | Algoritmo LL(1) con pila explícita |
| 7 | **Derivaciones** | Derivación izquierda y derecha |
| 8 | **Árbol Sintáctico** | Visualización con Graphviz y NetworkX |
| 9 | **Errores** | Manejo formal de errores sintácticos |

---

## 🚀 Ejecución con Docker (Recomendado)

```bash
# Clonar / entrar al directorio del proyecto
cd project/

# Construir y ejecutar
docker compose up --build -d

# Abrir en el navegador
open http://localhost:8501

# Ver logs
docker compose logs -f

# Detener
docker compose down
```

---

## 🏗️ Arquitectura del Proyecto

```
project/
├── docker-compose.yml          # Orquestación Docker
├── Dockerfile                  # Imagen Python 3.12 + Graphviz
├── requirements.txt            # Dependencias
├── pyproject.toml              # Configuración pytest
├── .env                        # Variables de entorno
│
├── app/
│   ├── main.py                 # Entrada Streamlit (12 páginas)
│   │
│   ├── parser/                 # Núcleo del analizador
│   │   ├── grammar/            # GIC formal G=(V,Σ,S,P)
│   │   │   └── grammar_definition.py
│   │   ├── lexer/              # Tokenizador léxico
│   │   │   └── lexer.py
│   │   ├── ll1/                # FIRST, FOLLOW, Tabla LL(1)
│   │   │   ├── first_follow.py
│   │   │   └── parse_table.py
│   │   ├── stack/              # Máquina de pila LL(1)
│   │   │   └── stack_machine.py
│   │   ├── derivations/        # Derivaciones izq/der
│   │   │   └── derivations.py
│   │   ├── syntax_tree/        # Árbol sintáctico (graphviz)
│   │   │   └── syntax_tree.py
│   │   └── validators/         # Pipeline validación
│   │       └── validators.py
│   │
│   ├── ui/pages/               # 12 páginas Streamlit
│   │   ├── home.py
│   │   ├── theory_gic.py
│   │   ├── formal_grammar.py
│   │   ├── ll1_grammar.py
│   │   ├── first_follow_page.py
│   │   ├── parse_table_page.py
│   │   ├── simulator.py
│   │   ├── stack_evaluation.py
│   │   ├── derivations_page.py
│   │   ├── syntax_tree_page.py
│   │   ├── test_cases.py
│   │   └── documentation.py
│   │
│   └── tests/                  # pytest (>80% cobertura)
│       ├── test_grammar.py
│       ├── test_lexer.py
│       ├── test_ll1.py
│       ├── test_parser.py
│       ├── test_derivations.py
│       └── test_stack.py
│
└── docs/
```

---

## 📐 Gramática Formal

### G = (V, Σ, S, P)

**V** = { S, PATH, PATH', FILE }

**Σ** = { DRIVE, BACKSLASH, FOLDER, FILENAME, DOT, EXT }

**S** = S (símbolo inicial)

**P** (producciones LL(1)):
```
P1:  S     → DRIVE PATH FILE
P2:  PATH  → BACKSLASH FOLDER PATH'
P3:  PATH  → ε
P4:  PATH' → BACKSLASH FOLDER PATH'
P5:  PATH' → ε
P6:  FILE  → FILENAME DOT EXT
```

### Transformación a LL(1)

La gramática original tenía **recursión izquierda**:
```
PATH → PATH BACKSLASH FOLDER | ε   ← recursión izquierda ⚠️
```

Se eliminó usando la técnica estándar `A → Aα | β ⟹ A → βA' | A' → αA' | ε`:
```
PATH  → BACKSLASH FOLDER PATH'   ✅
PATH' → BACKSLASH FOLDER PATH'   ✅
PATH' → ε                        ✅
```

---

## 🔤 Reglas del Lenguaje

### Unidad (DRIVE)
- Letras válidas: **A, B, C, D, E, F, G, H, J, K, L, M** (sin I)
- Formato: `X:\`

### Carpetas (FOLDER)
- Caracteres: letras, dígitos, guion `-`, punto `.`
- Debe iniciar con letra o dígito
- Longitud mínima: **2 caracteres**
- Prohibido: `--` y `..`

### Nombre de Archivo (FILENAME)
- Caracteres: letras, dígitos, guion bajo `_`
- `_` no puede iniciar, terminar, ni repetirse (`__`)

### Extensión (EXT)
- Solo letras y dígitos
- Máximo **3 caracteres**

---

## 📊 Conjuntos FIRST y FOLLOW

| No Terminal | FIRST | FOLLOW |
|------------|-------|--------|
| S | { DRIVE } | { $ } |
| PATH | { BACKSLASH, ε } | { FILENAME } |
| PATH' | { BACKSLASH, ε } | { FILENAME } |
| FILE | { FILENAME } | { $ } |

---

## 🔬 Algoritmo LL(1) con Pila

```
stack = [$, S]       ← inicializar pila
ip = 0               ← puntero de entrada

while stack:
    top = stack[-1]  ← peek
    a   = tokens[ip] ← token actual

    if top == $ and a == $:
        ACEPTAR ✅

    elif top es terminal and top == a:
        stack.pop()  ← MATCH
        ip += 1

    elif top es no_terminal:
        prod = M[top][a]   ← consultar tabla
        stack.pop()
        push(reversed(prod.rhs))  ← EXPANDIR

    else:
        ERROR ❌
```

---

## ✅ Ejemplos

### Rutas Válidas
```
C:\Users\mateo\archivo.txt
D:\Docs\tesis.pdf
E:\Music\song.mp3
A:\Proyecto-1\Docs.v2\main.py
C:\file.txt
```

### Rutas Inválidas
```
Z:\archivo.txt       ← unidad Z inválida
I:\archivo.txt       ← unidad I inválida
C:\\bad              ← separador doble
C:\--folder\f.txt    ← carpeta comienza con --
C:\folder\bad__f.txt ← doble __ en filename
C:\a\file.txt        ← carpeta de 1 char
C:\file.python       ← extensión > 3 chars
```

---

## 🧪 Tests

```bash
# Ejecutar dentro del contenedor
docker compose exec ll1-parser pytest

# O localmente (con venv activado)
cd project/
pip install -r requirements.txt
pytest --cov=app --cov-report=term-missing
```

Cobertura objetivo: **≥ 80%**

---

## 📚 Stack Tecnológico

| Componente | Tecnología |
|-----------|------------|
| Lenguaje | Python 3.12 |
| UI | Streamlit 1.35 |
| Árboles | Graphviz 0.20 |
| Grafos | NetworkX 3.3 |
| Visualización | Matplotlib 3.9 |
| Tests | pytest 8.2 |
| Cobertura | pytest-cov |
| Contenedor | Docker + compose |

---

## 📖 Referencias

1. Aho, Lam, Sethi, Ullman — *Compilers: Principles, Techniques, and Tools* (Dragon Book)
2. Sipser — *Introduction to the Theory of Computation*
3. Hopcroft, Motwani, Ullman — *Introduction to Automata Theory, Languages, and Computation*

---

*Proyecto académico — Lenguajes y Autómatas / Teoría de Compiladores*
