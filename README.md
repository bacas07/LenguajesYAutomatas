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
| 6 | **Stack Machine** | Algoritmo LL(1) con pila explícita y traza paso a paso |
| 7 | **Derivaciones** | Derivación izquierda y derecha con pasos detallados |
| 8 | **Árbol Sintáctico** | Visualización con Graphviz y NetworkX/Matplotlib |
| 9 | **NLTK ChartParser** | Análisis alternativo con NLTK y árbol de derivación |
| 10 | **Validador** | Validación en tiempo real con tokens coloreados e historial |
| 11 | **Errores** | Manejo formal de errores léxicos y sintácticos |

---

## 🚀 Ejecución con Docker (Recomendado)

```bash
# Entrar al directorio del proyecto
cd project/

# Construir y ejecutar
docker compose up --build -d

# Abrir en el navegador
open http://localhost:8501

# Ver logs en tiempo real
docker compose logs -f

# Detener
docker compose down
```

El contenedor instala automáticamente Graphviz (sistema) y todos los paquetes Python,
y descarga los datos de NLTK (`punkt`) en tiempo de build.

---

## 🖥️ Ejecución Local

```bash
cd project/

# Crear entorno virtual
python3.12 -m venv .venv
source .venv/bin/activate

# Instalar dependencias (requiere Graphviz instalado en el sistema)
pip install -r requirements.txt

# Ejecutar la aplicación
streamlit run app/main.py
```

> **macOS:** `brew install graphviz`  
> **Linux:** `apt-get install graphviz graphviz-dev`

---

## 🏗️ Arquitectura del Proyecto

```
project/
├── docker-compose.yml          # Orquestación Docker
├── Dockerfile                  # Imagen Python 3.12 + Graphviz (sistema)
├── requirements.txt            # Dependencias Python
├── pyproject.toml              # Configuración pytest + cobertura
│
├── app/
│   ├── main.py                 # Entrada Streamlit (13 páginas)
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
│   │   ├── syntax_tree/        # Árbol sintáctico (graphviz + networkx)
│   │   │   └── syntax_tree.py
│   │   ├── nltk_parser/        # ChartParser alternativo (NLTK)
│   │   │   └── parser_logic.py
│   │   └── validators/         # Pipeline de validación completo
│   │       └── validators.py
│   │
│   ├── ui/pages/               # 13 páginas Streamlit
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
│   │   ├── nltk_analysis.py
│   │   ├── validador.py
│   │   ├── test_cases.py
│   │   └── documentation.py
│   │
│   └── tests/                  # pytest (≥80% cobertura — configurado en pyproject.toml)
│       ├── test_grammar.py
│       ├── test_lexer.py
│       ├── test_ll1.py
│       ├── test_parser.py
│       └── test_derivations.py
│
└── docs/
```

---

## 🖼️ Vistas de la Aplicación (13 páginas)

### 1. 🏠 Inicio (`home.py`)

Página de bienvenida con descripción general del proyecto.

**Contenido:**
- Métricas rápidas: tipo de parser (LL(1)), lookahead (1 token), número de producciones (6) y no terminales (4)
- Descripción del objetivo académico con lista de competencias demostradas
- Ejemplos de rutas válidas e inválidas con código resaltado
- Diagrama ASCII del flujo completo del sistema: Entrada → Lexer → Parser LL(1) → Derivaciones / Árbol Sintáctico

---

### 2. 📚 Teoría GIC (`theory_gic.py`)

Referencia teórica formal sobre Gramáticas Independientes del Contexto y el algoritmo LL(1).

**Pestañas:**

| Pestaña | Contenido |
|---------|-----------|
| **Definición GIC** | Definición formal G = (V, Σ, S, P) con notación matemática, forma de las producciones, derivaciones directas y lenguaje generado L(G) |
| **¿Qué es LL(1)?** | Condiciones necesarias: sin recursión izquierda, sin ambigüedad, condición de disjunción de FIRST/FOLLOW |
| **Algoritmo LL(1)** | Descripción paso a paso del algoritmo de parsing descendente con tabla y pila |
| **Pseudocódigo** | Pseudocódigo completo del algoritmo con comentarios académicos |

---

### 3. 📐 Gramática Formal (`formal_grammar.py`)

Muestra la Gramática Independiente del Contexto formal del proyecto.

**Contenido:**
- **V — No Terminales:** tabla con símbolo y descripción de cada no terminal (`S`, `BODY`, `ITEM`, `FILE`)
- **Σ — Terminales:** tabla con token y descripción de cada terminal (`DRIVE`, `BACKSLASH`, `FOLDER`, `FILENAME`, `DOT`, `EXT`)
- **S — Símbolo Inicial:** `S` representa una ruta Windows completa
- **Parámetros del lenguaje:** métricas de |V|, |Σ| y |P|
- **P — Conjunto de Producciones:** cada producción en un expansor interactivo con número, regla, descripción e índice

---

### 4. ⚙️ Gramática LL(1) (`ll1_grammar.py`)

Explica el proceso de transformación de la gramática original a su versión LL(1).

**Pestañas:**

| Pestaña | Contenido |
|---------|-----------|
| **Gramática Original** | Producciones con recursión izquierda; muestra el problema: `PATH → PATH BACKSLASH FOLDER` causaría bucle infinito en un parser LL(1) |
| **Transformaciones** | Lista interactiva de cada transformación: antes/después con explicación formal. Reestructuración con no terminales auxiliares `BODY` e `ITEM` |
| **Gramática LL(1)** | Gramática final libre de recursión izquierda, con verificación de la condición LL(1): `FIRST(FOLDER BODY) ∩ FIRST(FILE) = ∅` |

**Técnica de transformación:**

| Gramática Original | Gramática LL(1) |
|---|---|
| `S → DRIVE PATH FILE` | `S → DRIVE BODY` |
| `PATH → PATH \ FOLDER` | `BODY → \ ITEM` |
| `PATH → ε` | `ITEM → FOLDER BODY` |
| `FILE → FILENAME . EXT` | `ITEM → FILE` |
| | `FILE → FILENAME . EXT` |

---

### 5. ∑ FIRST y FOLLOW (`first_follow_page.py`)

Muestra el cálculo automático de los conjuntos FIRST y FOLLOW a partir de la gramática LL(1).

**Pestañas:**

| Pestaña | Contenido |
|---------|-----------|
| **FIRST Sets** | Tabla de FIRST para cada no terminal + tabla de FIRST para cada producción individual, calculados dinámicamente |
| **FOLLOW Sets** | Tabla de FOLLOW para cada no terminal con las 3 reglas formales aplicadas |
| **Explicación Algoritmos** | Pseudocódigo comentado de `compute_first` y `compute_follow` con las reglas de inducción |

**Resultados:**

| No Terminal | FIRST | FOLLOW |
|------------|-------|--------|
| S | { DRIVE } | { $ } |
| BODY | { BACKSLASH } | { $ } |
| ITEM | { FOLDER, FILENAME } | { $ } |
| FILE | { FILENAME } | { $ } |

---

### 6. 📊 Tabla LL(1) (`parse_table_page.py`)

Construye y muestra la tabla de parsing M[No Terminal][Terminal].

**Contenido:**
- Indicador verde/rojo de validez LL(1) (conflictos detectados automáticamente)
- Tabla M[NT][T] completa con celdas resaltadas en verde (producción asignada) o gris (celda vacía `—`)
- Expansor con el algoritmo de construcción: reglas para asignar producciones usando FIRST y FOLLOW
- Lista numerada de todas las producciones de la gramática LL(1) con descripción

---

### 7. 🔬 Simulador de Parsing (`simulator.py`)

Interfaz principal de análisis: acepta una ruta y ejecuta el pipeline LL(1) completo.

**Funcionalidades:**
- Entrada de texto libre + selector de ejemplos predefinidos (válidos e inválidos)
- **Modo Explicación Académica** (checkbox): añade descripciones detalladas de cada fase
- Badge visual `CADENA ACEPTADA` / `CADENA RECHAZADA`
- **Fase 1 — Tokens:** tarjetas coloreadas por tipo con tipo y valor de cada token
- **Fase 2 — Traza de la pila:** tabla paso a paso (Paso / Pila / Entrada Restante / Token Actual / Producción / Acción)
- **Fase 3 — Derivación izquierda:** secuencia completa de formas sentenciales
- **Fase 4 — Árbol sintáctico:** árbol Graphviz renderizado inline
- **Errores:** mensaje de error léxico o sintáctico con explicación académica del tipo de error

---

### 8. 📦 Evaluación con Pila (`stack_evaluation.py`)

Vista especializada en la traza detallada de la máquina de pila LL(1).

**Contenido:**
- Badge de aceptación/rechazo
- **Tabla de pasos completa** con columnas: Paso, Pila (top→), Entrada Restante, Token Actual, Producción, Acción
- Filas coloreadas según la acción:
  - 🟢 Verde → `Aceptar`
  - 🔴 Rojo → `Error`
  - 🔵 Azul → `Match`
  - Gris → `Expandir`
- **Modo Explicación Académica** (checkbox): justificación formal de cada paso (qué regla de la tabla se consultó, qué producción se expandió)
- Métricas al final: total de pasos, matches realizados, expansiones, resultado final

---

### 9. 🌿 Derivaciones (`derivations_page.py`)

Genera y muestra las derivaciones izquierda y derecha de una ruta válida.

**Pestañas:**

| Pestaña | Contenido |
|---------|-----------|
| **Derivación Izquierda** | Secuencia de formas sentenciales expandiendo siempre el no terminal más a la izquierda. Cada paso muestra la forma sentencial y la producción aplicada. Es idéntica a los pasos del parser LL(1) |
| **Derivación Derecha** | Secuencia equivalente expandiendo siempre el no terminal más a la derecha |
| **Teoría** | Definición formal de derivación directa, izquierda, derecha, y relación con el árbol sintáctico |

---

### 10. 🌳 Árbol Sintáctico (`syntax_tree_page.py`)

Visualiza el árbol de derivación completo de una ruta válida.

**Pestañas:**

| Pestaña | Contenido |
|---------|-----------|
| **Árbol Visual (Graphviz)** | Árbol renderizado con Graphviz: 🟢 nodos verdes = no terminales, 🔵 nodos azules = terminales (con valor léxico real) |
| **Grafo NetworkX** | Mismo árbol con NetworkX + Matplotlib, layout jerárquico (`graphviz_layout` con `prog=dot`), leyenda de colores |
| **Teoría** | Definición formal del árbol sintáctico y su relación con las derivaciones |

El árbol se construye siguiendo la derivación izquierda: la raíz es `S`, cada producción A → α genera nodos hijos por cada símbolo de α, y los terminales son hojas con el valor léxico.

---

### 11. 🧠 Análisis NLTK (`nltk_analysis.py`)

Análisis alternativo e independiente usando el `ChartParser` de NLTK como validación cruzada.

**Contenido:**
- Definición formal G = (V, Σ, P, S) con los valores específicos de la gramática NLTK (V = {S, BODY, ITEM, FILE}, 5 producciones P1–P5)
- Tabla de producciones P con índice y regla
- Tokenización de la entrada con tokens coloreados por tipo
- **Árbol de derivación** generado por ChartParser renderizado con Graphviz
- **Árbol en formato texto** (pretty-print estilo NLTK)
- **Pasos de derivación izquierda** extraídos del árbol NLTK
- Mensaje de error jerárquico si la cadena es inválida (indica qué componente falla y por qué)

---

### 12. ⚡ Validador en Tiempo Real (`validador.py`)

Validador interactivo que muestra el análisis completo al instante.

**Funcionalidades:**
- Campo de texto principal con análisis automático al escribir
- **10 ejemplos rápidos** en botones (válidos e inválidos)
- **Historial de sesión:** guarda las últimas 20 rutas analizadas con resultado, con botón para limpiar
- Badge de resultado con color por validez
- **Tokens coloreados** por tipo: 🟡 DRIVE · ⬜ BACKSLASH · 🟢 FOLDER · 🔵 FILENAME · 🟣 DOT · 🩷 EXT
- Tabla completa de tokens con tipo, valor y posición en la cadena
- Traza de pila resumida
- Derivación izquierda compacta

---

### 13. ✅ Casos de Prueba (`test_cases.py`)

Batería de 25 casos de prueba predefinidos con resultado esperado y validador personalizado.

**Contenido:**
- **Validador personalizado:** campo de texto para probar cualquier cadena con botón de validación manual
- **Batería completa:** 25 casos organizados por categoría:

| Categoría | Cantidad | Ejemplos |
|-----------|----------|---------|
| ✅ Rutas válidas | 8 | Estándar, profundas, con guiones, extensiones numéricas |
| ❌ Unidades inválidas | 3 | Z, I, N |
| ❌ Separadores | 1 | `\\` doble |
| ❌ Carpetas inválidas | 6 | `--`, `..`, longitud 1, termina en punto/guion, con `_` |
| ❌ Archivos inválidos | 4 | `__`, inicia/termina con `_`, con guion |
| ❌ Extensiones inválidas | 3 | > 3 chars, vacía, sin extensión |

- Métricas en tiempo real: total de casos, pasados, fallados, tasa de aceptación

---

## 🔧 Módulos del Parser

### `grammar/grammar_definition.py`

Define las estructuras de datos para la gramática formal:

- **Constantes de token:** `DRIVE_TOKEN`, `FOLDER_TOKEN`, `FILENAME_TOKEN`, `EXT_TOKEN`, `BACKSLASH_TOKEN`, `DOT_TOKEN`, `EOF_TOKEN`
- **`Production`** — dataclass: `lhs`, `rhs`, `index`, `description`; métodos `__str__()` y `to_latex()`
- **`Grammar`** — dataclass G = (V, Σ, S, P); métodos `get_productions_for()`, `is_terminal()`, `is_non_terminal()`
- **`build_original_grammar()`** — gramática con recursión izquierda
- **`build_ll1_grammar()`** — gramática LL(1) transformada (5 producciones)
- **`TRANSFORMATIONS_APPLIED`** — lista de transformaciones con `name`, `original`, `transformed`, `explanation`
- **`NON_TERMINAL_DESCRIPTIONS`**, **`TERMINAL_DESCRIPTIONS`** — diccionarios de descripciones para la UI

---

### `lexer/lexer.py`

Convierte una cadena de ruta Windows en una lista de tokens.

**Reglas de validación por token:**

| Token | Restricciones |
|-------|--------------|
| `DRIVE` | Letras A–M (sin I), seguido de `:\` |
| `BACKSLASH` | Carácter `\` — separador de segmentos |
| `FOLDER` | Inicia/termina con `[A-Za-z0-9]`, mínimo 2 chars, sin `--` ni `..`, sin `_` |
| `FILENAME` | Inicia/termina con `[A-Za-z0-9]`, puede contener `_` en el medio, sin `__` |
| `DOT` | Carácter `.` — separador nombre–extensión |
| `EXT` | Solo `[A-Za-z0-9]`, máximo 3 chars |
| `$` | EOF — agregado automáticamente al final |

**API:**
- **`Token`** — dataclass frozen: `kind`, `value`, `position`
- **`LexerError`** — excepción con `position` y `value`
- **`tokenize(path: str) → List[Token]`** — función principal; lanza `LexerError` si falla

---

### `ll1/first_follow.py`

Implementa los algoritmos estándar del Dragon Book:

- **`compute_first(grammar) → Dict[str, Set[str]]`**
  - Si X es terminal: FIRST(X) = {X}
  - Si X → ε: agrega ε a FIRST(X)
  - Si X → Y₁Y₂...Yₖ: agrega FIRST(Yᵢ) propagando ε según corresponda
- **`compute_follow(grammar, first) → Dict[str, Set[str]]`**
  - $ ∈ FOLLOW(S)
  - Si B → αAβ: FIRST(β)\{ε} ⊆ FOLLOW(A)
  - Si B → αA o ε ∈ FIRST(β): FOLLOW(B) ⊆ FOLLOW(A)
- **`_first_of_sequence(symbols, first)`** — calcula FIRST de una secuencia de símbolos

### `ll1/parse_table.py`

- **`build_parse_table(grammar) → ParseTableResult`** — construye M[NT][T]:
  - Para A → α: agrega en M[A][a] para cada a ∈ FIRST(α)\{ε}
  - Si ε ∈ FIRST(α): agrega en M[A][b] para cada b ∈ FOLLOW(A)
  - Detecta conflictos (múltiples producciones en la misma celda)
- **`ParseTableResult`** — dataclass: `table`, `is_ll1` (bool), `conflicts` (lista de tuplas)

---

### `stack/stack_machine.py`

Implementa el algoritmo de parsing descendente predictivo con registro académico:

- **`StackStep`** — dataclass: `step`, `stack`, `remaining_input`, `current_token`, `production`, `action`, `explanation`
- **`ParseResult`** — dataclass: `accepted`, `steps`, `error_message`, `error_position`, `applied_productions`
- **`parse(tokens, grammar, table) → ParseResult`** — algoritmo LL(1):
  1. Inicializa pila con `[$, S]`
  2. Si top == $ y token == $ → **Aceptar**
  3. Si top es terminal y coincide → **Match** (pop + avanzar IP)
  4. Si top es no terminal y M[top][token] existe → **Expandir** (pop + push en orden inverso)
  5. Caso contrario → **Error sintáctico** (registra posición y descripción del error)

---

### `derivations/derivations.py`

Genera derivaciones a partir de las producciones aplicadas por el parser:

- **`DerivationStep`** — dataclass: `step`, `sentential_form`, `production_applied`
- **`build_leftmost_derivation(grammar, productions) → List[DerivationStep]`** — expande el no terminal más a la izquierda en cada paso
- **`build_rightmost_derivation(grammar, productions) → List[DerivationStep]`** — expande el no terminal más a la derecha
- **`format_leftmost_derivation(grammar, productions) → str`** — cadena formateada para visualización en UI

---

### `syntax_tree/syntax_tree.py`

Construye y exporta el árbol de derivación:

- **`TreeNode`** — dataclass: `node_id`, `symbol`, `value`, `children`, `is_terminal`
- **`SyntaxTree`**:
  - **`build(grammar, applied_productions, tokens)`** — construye el árbol siguiendo la derivación izquierda con una pila de nodos pendientes de expansión
  - **`to_graphviz() → graphviz.Digraph`** — nodos verdes = NT, nodos azules = terminales con valor léxico
  - **`to_networkx() → nx.DiGraph`** — DiGraph con atributos `label` e `is_terminal` por nodo

---

### `nltk_parser/parser_logic.py`

Implementación alternativa e independiente con NLTK ChartParser:

- **`build_nltk_grammar() → CFG`** — define la GIC con `nltk.CFG.fromstring()` usando los mismos tokens como categorías preterminal
- **`parse_path(path: str) → NLTKParseResult`** — tokeniza con el lexer propio y analiza con `ChartParser`
- **`get_derivation_steps(tree) → List[str]`** — extrae pasos de derivación izquierda del árbol NLTK
- **`tree_to_graphviz_source(tree) → str`** — convierte árbol NLTK a fuente DOT para Graphviz
- **`tree_to_pretty_str(tree) → str`** — representación en texto estilo NLTK
- **`NLTKParseResult`** — dataclass: `accepted`, `tree`, `derivation_steps`, `error_message`

---

### `validators/validators.py`

Orquesta el pipeline completo Lexer → Parser → Árbol → Derivaciones:

- **`ValidationResult`** — dataclass que agrupa todos los resultados: `path`, `is_valid`, `tokens`, `parse_result`, `leftmost_derivation`, `rightmost_derivation`, `syntax_tree`, `lex_error`, `parse_error`
- **`validate_path(path: str) → ValidationResult`** — función principal usada por todas las páginas UI:
  1. `tokenize(path)` — captura `LexerError`
  2. `parse(tokens, grammar, table)` — captura errores sintácticos
  3. Si acepta: construye `SyntaxTree`, `leftmost_derivation`, `rightmost_derivation`
  4. Retorna `ValidationResult` completo

---

## 🔄 Flujo del Pipeline

```
Entrada: "C:\Users\mateo\archivo.txt"
          │
          ▼
   ┌──────────────┐
   │    LEXER     │  tokenize(path)
   │  lexer.py    │  → [DRIVE("C:"), BACKSLASH, FOLDER("Users"),
   └──────┬───────┘     BACKSLASH, FOLDER("mateo"), BACKSLASH,
          │              FILENAME("archivo"), DOT, EXT("txt"), $]
          ▼
   ┌──────────────┐
   │  PARSER LL(1)│  parse(tokens, grammar, table)
   │ stack_machine│  → ParseResult(accepted=True, steps=[...])
   └──────┬───────┘
          │
   ┌──────┴────────────────────────────┐
   ▼                ▼                  ▼
┌──────────┐  ┌──────────┐  ┌─────────────────┐
│Derivación│  │Derivación│  │  Árbol Sint.    │
│Izquierda │  │ Derecha  │  │ Graphviz / NX   │
└──────────┘  └──────────┘  └─────────────────┘
```

---

## 📐 Gramática Formal

### G = (V, Σ, S, P) — Versión LL(1)

**V** = { S, BODY, ITEM, FILE }

**Σ** = { DRIVE, BACKSLASH, FOLDER, FILENAME, DOT, EXT }

**S** = S (símbolo inicial)

**P** (producciones LL(1)):
```
P1:  S    → DRIVE BODY
P2:  BODY → BACKSLASH ITEM
P3:  ITEM → FOLDER BODY
P4:  ITEM → FILE
P5:  FILE → FILENAME DOT EXT
```

### Gramática Original (con recursión izquierda)

```
S     → DRIVE PATH FILE
PATH  → PATH BACKSLASH FOLDER   ← recursión izquierda ⚠️
PATH  → ε
FILE  → FILENAME DOT EXT
```

### Transformación a LL(1)

| Gramática Original | Gramática LL(1) |
|---|---|
| `S → DRIVE PATH FILE` | `S → DRIVE BODY` |
| `PATH → PATH \ FOLDER` | `BODY → \ ITEM` |
| `PATH → ε` | `ITEM → FOLDER BODY` |
| `FILE → FILENAME . EXT` | `ITEM → FILE` |
| | `FILE → FILENAME . EXT` |

**Verificación LL(1):** `FIRST(FOLDER BODY) ∩ FIRST(FILE) = {FOLDER} ∩ {FILENAME} = ∅` ✅

---

## 🔤 Reglas del Lenguaje

### Unidad (DRIVE)
- Letras válidas: **A, B, C, D, E, F, G, H, J, K, L, M** (sin I — confusión visual con 1)
- Formato obligatorio: `X:\`

### Carpetas (FOLDER)
- Caracteres: letras, dígitos, guion `-`, punto `.`
- Debe iniciar y terminar con letra o dígito
- Longitud mínima: **2 caracteres**
- Prohibido: `--` y `..`; no se permite `_`

### Nombre de Archivo (FILENAME)
- Caracteres: letras, dígitos, guion bajo `_`
- Debe iniciar y terminar con letra o dígito (no con `_`)
- Prohibido: `__` (doble guion bajo)

### Extensión (EXT)
- Solo letras y dígitos
- Longitud: **1–3 caracteres**

---

## 📊 Conjuntos FIRST y FOLLOW

| No Terminal | FIRST | FOLLOW |
|------------|-------|--------|
| S | { DRIVE } | { $ } |
| BODY | { BACKSLASH } | { $ } |
| ITEM | { FOLDER, FILENAME } | { $ } |
| FILE | { FILENAME } | { $ } |

---

## 📋 Tabla LL(1) — M[NT][T]

| NT \ T | DRIVE | BACKSLASH | FOLDER | FILENAME | DOT | EXT | $ |
|--------|-------|-----------|--------|----------|-----|-----|---|
| **S** | S → DRIVE BODY | — | — | — | — | — | — |
| **BODY** | — | BODY → \ ITEM | — | — | — | — | — |
| **ITEM** | — | — | ITEM → FOLDER BODY | ITEM → FILE | — | — | — |
| **FILE** | — | — | — | FILE → FILENAME DOT EXT | — | — | — |

---

## 🔬 Algoritmo LL(1) con Pila

```
stack = [$, S]        ← inicializar pila
ip    = 0             ← puntero de entrada

while stack:
    top = stack[-1]   ← peek (sin pop)
    a   = tokens[ip]  ← token actual

    if top == $ and a == $:
        ACEPTAR ✅

    elif top es terminal:
        if top == a.kind:
            stack.pop()   ← MATCH
            ip += 1
        else:
            ERROR ❌ — "esperaba X, recibí Y"

    elif top es no_terminal:
        prod = M[top][a.kind]
        if prod:
            stack.pop()
            for sym in reversed(prod.rhs):
                stack.push(sym)   ← EXPANDIR
        else:
            ERROR ❌ — "no hay producción para M[top][a]"
```

---

## ✅ Ejemplos

### Rutas Válidas
```
C:\Users\mateo\archivo.txt           ← estándar, carpeta + archivo
D:\Docs\tesis.pdf                    ← unidad D, carpeta simple
E:\Music\song.mp3                    ← extensión numérica
A:\Proyecto-1\Docs.v2\main.py        ← carpeta con guion y punto en medio
C:\file.txt                          ← archivo directamente en la unidad
M:\a1\readme.md                      ← unidad M válida
H:\carpeta\sub-dir\doc_2025.txt      ← ruta profunda, guion bajo en archivo
B:\folder\file.py                    ← unidad B válida
```

### Rutas Inválidas
```
Z:\archivo.txt         ← unidad Z inválida (solo A–M sin I)
I:\archivo.txt         ← unidad I inválida
N:\folder\file.txt     ← unidad N inválida
C:\\bad                ← separador doble \\
C:\--folder\f.txt      ← carpeta comienza con --
C:\..bad\file.txt      ← carpeta con ..
C:\a\file.txt          ← carpeta de 1 char (mínimo 2)
C:\folder.\file.txt    ← carpeta termina con punto
C:\folder\bad__f.txt   ← doble __ en filename
C:\folder\_bad.txt     ← filename inicia con _
C:\folder\my-file.txt  ← guion no permitido en filename
C:\folder\file.toolong ← extensión > 3 chars
C:\folder\file.        ← sin extensión (punto final)
```

---

## 🧪 Tests

```bash
# Ejecutar dentro del contenedor
docker compose exec ll1-parser pytest

# O localmente (con venv activado)
cd project/
pip install -r requirements.txt
pytest
```

La cobertura mínima (**≥ 80%**) está configurada automáticamente en `pyproject.toml`.  
Los módulos de UI (`app/ui/`, `app/main.py`) están excluidos del cálculo de cobertura.

### Archivos de Test

| Archivo | Cobertura |
|---------|-----------|
| `test_grammar.py` | `grammar_definition.py` — construcción de GIC, producciones, símbolos |
| `test_lexer.py` | `lexer.py` — tokenización, validación por tipo de token, errores léxicos |
| `test_ll1.py` | `first_follow.py`, `parse_table.py` — FIRST, FOLLOW, tabla LL(1), conflictos |
| `test_parser.py` | `stack_machine.py` — parsing de rutas válidas e inválidas, pasos de la pila |
| `test_derivations.py` | `derivations.py` — derivaciones izquierda y derecha, formas sentenciales |

---

## 📚 Stack Tecnológico

| Componente | Tecnología |
|-----------|------------|
| Lenguaje | Python 3.12 |
| UI | Streamlit 1.35.0 |
| Parser alternativo | NLTK 3.8.1 (ChartParser) |
| Parser con Lark | Lark 1.1.9 |
| Árboles | Graphviz 0.20.3 |
| Grafos | NetworkX 3.2.1 |
| Visualización | Matplotlib 3.8.4 |
| Tablas | pandas 2.2.2 |
| Imágenes | Pillow 10.3.0 |
| Tests | pytest 8.2.1 |
| Cobertura | pytest-cov 5.0.0 |
| Linting | flake8 7.0.0 / mypy 1.10.0 |
| Formato | black 24.4.2 |
| Contenedor | Docker + Compose |

---

## 📖 Referencias

1. Aho, Lam, Sethi, Ullman — *Compilers: Principles, Techniques, and Tools* (Dragon Book), 2ª ed.
2. Sipser — *Introduction to the Theory of Computation*, 3ª ed.
3. Hopcroft, Motwani, Ullman — *Introduction to Automata Theory, Languages, and Computation*, 3ª ed.
4. NLTK Project — *Natural Language Toolkit* — https://www.nltk.org/

---

*Proyecto académico — Lenguajes y Autómatas / Teoría de Compiladores*
