"""Página: Casos de Prueba automáticos."""
import streamlit as st
import pandas as pd
from app.parser.validators import validate_path

TEST_CASES = [
    # (ruta, esperado_válido, descripción)
    (r"C:\Users\mateo\archivo.txt",   True,  "Ruta estándar con carpeta y archivo"),
    (r"D:\Docs\tesis.pdf",            True,  "Carpeta simple + extensión corta"),
    (r"E:\Music\song.mp3",            True,  "Extensión numérica"),
    (r"A:\Proyecto-1\Docs.v2\main.py",True,  "Carpeta con guion y punto en medio"),
    (r"C:\file.txt",                  True,  "Archivo directamente en unidad"),
    (r"M:\a1\readme.md",              True,  "Unidad válida M"),
    (r"H:\carpeta\sub-dir\doc_2025.txt", True, "Ruta profunda con guion bajo en archivo"),
    (r"B:\folder\file.py",            True,  "Unidad B válida"),
    # Unidades inválidas
    (r"Z:\archivo.txt",               False, "Unidad Z inválida (solo A-M sin I)"),
    (r"I:\archivo.txt",               False, "Unidad I inválida"),
    (r"N:\folder\file.txt",           False, "Unidad N inválida (solo A-M)"),
    # Separadores
    (r"C:\\bad",                      False, "Separador doble \\\\"),
    # Carpetas inválidas
    (r"C:\--folder\file.txt",         False, "Carpeta inicia con --"),
    (r"C:\..bad\file.txt",            False, "Carpeta con .."),
    (r"C:\a\file.txt",                False, "Carpeta de 1 char (mínimo 2)"),
    (r"C:\folder.\file.txt",          False, "Carpeta termina con punto"),
    (r"C:\folder-\file.txt",          False, "Carpeta termina con guion"),
    (r"C:\my_folder\file.txt",        False, "Carpeta con guion bajo"),
    # Archivos inválidos
    (r"C:\folder\bad__file.txt",      False, "Archivo con __ (doble guion bajo)"),
    (r"C:\folder\_bad.txt",           False, "Archivo inicia con _"),
    (r"C:\folder\bad_.txt",           False, "Archivo termina con _"),
    (r"C:\folder\my-file.txt",        False, "Archivo con guion"),
    # Extensiones inválidas
    (r"C:\folder\file.toolong",       False, "Extensión > 3 chars"),
    (r"C:\folder\file.",              False, "Sin extensión (punto final)"),
    (r"C:\folder\file",               False, "Sin punto ni extensión"),
]


def render() -> None:
    st.markdown('<div class="section-title">✅ Casos de Prueba</div>',
                unsafe_allow_html=True)

    # ─── Validador personalizado ──────────────────────────────────────────────
    st.markdown("### 🧪 Validar tu Propia Cadena")

    col_in, col_btn = st.columns([5, 1])
    with col_in:
        custom_path = st.text_input(
            "Ingresa una ruta Windows para validar:",
            placeholder=r"Ej: C:\Users\nombre\documento.txt",
            label_visibility="collapsed",
        )
    with col_btn:
        validate_btn = st.button("Validar", type="primary", use_container_width=True)

    if custom_path.strip() and validate_btn:
        _show_custom_result(custom_path.strip())
    elif custom_path.strip():
        st.caption("Pulsa **Validar** para analizar la ruta.")

    st.divider()

    # ─── Batería de pruebas ───────────────────────────────────────────────────
    st.markdown("### Batería Completa de Pruebas")
    st.markdown("""
Ejecuta todos los casos de prueba y verifica que el parser
produzca el resultado esperado.
    """)

    if st.button("▶️ Ejecutar Todos los Tests", type="primary"):
        _run_tests()
    else:
        # Mostrar tabla de casos
        rows = []
        for path, expected, desc in TEST_CASES:
            rows.append({
                "Ruta": path,
                "Esperado": "✅ Válida" if expected else "❌ Inválida",
                "Descripción": desc,
            })
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        st.info("Haz clic en **Ejecutar Todos los Tests** para ver resultados.")


def _show_custom_result(path: str) -> None:
    result = validate_path(path)

    if result.is_valid:
        st.success(f"✅ **CADENA ACEPTADA** — `{path}`")
    else:
        st.error(f"❌ **CADENA RECHAZADA** — `{path}`")

    col1, col2 = st.columns(2)

    with col1:
        if result.tokens:
            st.markdown("**Tokens generados:**")
            token_md = " → ".join(
                f"`{t.kind}({t.value!r})`" for t in result.tokens
            )
            st.markdown(token_md)

    with col2:
        error = result.lex_error or result.parse_error
        if error:
            st.markdown("**Error detectado:**")
            st.warning(error)
        elif result.is_valid:
            prods = result.parse_result.applied_productions if result.parse_result else []
            st.markdown(f"**Producciones aplicadas:** {len(prods)}")


def _run_tests() -> None:
    passed = 0
    failed = 0
    rows = []

    progress = st.progress(0)

    for i, (path, expected, desc) in enumerate(TEST_CASES):
        result = validate_path(path)
        actual = result.is_valid

        ok = actual == expected
        if ok:
            passed += 1
            status = "✅ PASS"
        else:
            failed += 1
            status = "❌ FAIL"

        error_info = result.lex_error or result.parse_error or ""

        rows.append({
            "Estado": status,
            "Ruta": path,
            "Esperado": "Válida" if expected else "Inválida",
            "Obtenido": "Válida" if actual else "Inválida",
            "Descripción": desc,
            "Error": error_info[:60] if error_info else "—",
        })

        progress.progress((i + 1) / len(TEST_CASES))

    progress.empty()

    # ─── Métricas ─────────────────────────────────
    total = len(TEST_CASES)
    coverage = round((passed / total) * 100, 1)
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Tests", total)
    col2.metric("✅ Pasados", passed)
    col3.metric("❌ Fallidos", failed)
    col4.metric("Cobertura", f"{coverage}%")

    if failed == 0:
        st.success(f"🎉 ¡Todos los tests pasaron! ({passed}/{total})")
    else:
        st.warning(f"⚠️ {failed} tests fallaron de {total}")

    st.divider()

    # ─── Tabla detallada ──────────────────────────
    df = pd.DataFrame(rows)

    def color_status(val: str) -> str:
        if "PASS" in val:
            return "background-color:#052e16;color:#4ade80;font-weight:bold"
        return "background-color:#450a0a;color:#f87171;font-weight:bold"

    styled = df.style.applymap(color_status, subset=["Estado"])
    st.dataframe(styled, use_container_width=True, hide_index=True)

    # ─── Análisis de fallos ───────────────────────
    failures = [r for r in rows if "FAIL" in r["Estado"]]
    if failures:
        st.divider()
        st.markdown("### ❌ Análisis de Fallos")
        for f in failures:
            st.error(f"**{f['Ruta']}**\nEsperado: {f['Esperado']} | Obtenido: {f['Obtenido']}\n{f['Error']}")
