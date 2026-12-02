from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

doc = Document()

# Márgenes de 2,5 cm en toda la hoja
for section in doc.sections:
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

# Estilo base: Calibri 11, interlineado sencillo
normal_style = doc.styles["Normal"]
normal_style.font.name = "Calibri"
normal_style.font.size = Pt(11)
normal_style.paragraph_format.line_spacing = 1.0
normal_style.paragraph_format.space_before = Pt(0)
normal_style.paragraph_format.space_after = Pt(3)


def set_cell_shading(cell, fill_hex):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    tc_pr.append(shd)


def add_heading_1(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.bold = True
    run.font.name = "Calibri"
    run.font.size = Pt(12)
    run.font.color.rgb = RGBColor(0x10, 0x2A, 0x43)
    return p


def add_heading_2(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(1.5)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.bold = True
    run.font.name = "Calibri"
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor(0x1E, 0x4E, 0x79)
    return p


def add_para(text, bold_prefix=None):
    p = doc.add_paragraph()
    if bold_prefix:
        r_b = p.add_run(bold_prefix)
        r_b.bold = True
        r_b.font.name = "Calibri"
        r_b.font.size = Pt(11)
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(11)
    return p


def add_bullet(text, bold_prefix=None):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    if bold_prefix:
        r_b = p.add_run(bold_prefix)
        r_b.bold = True
        r_b.font.name = "Calibri"
        r_b.font.size = Pt(11)
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(11)
    return p


def add_table(headers, rows, font_size=9.5):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = ""
        p = hdr_cells[i].paragraphs[0]
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        r = p.add_run(h)
        r.bold = True
        r.font.name = "Calibri"
        r.font.size = Pt(font_size)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        set_cell_shading(hdr_cells[i], "102A43")

    for row_data in rows:
        row_cells = table.add_row().cells
        for i, val in enumerate(row_data):
            row_cells[i].text = ""
            p = row_cells[i].paragraphs[0]
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            r = p.add_run(str(val))
            r.font.name = "Calibri"
            r.font.size = Pt(font_size)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(2)
    return table


# =============================================================================
# PORTADA (No cuenta en el límite de 5 páginas)
# =============================================================================
p_univ = doc.add_paragraph()
p_univ.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_univ.paragraph_format.space_before = Pt(36)
r_u = p_univ.add_run("UNIVERSIDAD SAN SEBASTIÁN\nFacultad de Ingeniería, Arquitectura y Diseño\nIntroducción a la Ciencia de Datos")
r_u.bold = True
r_u.font.size = Pt(14)
r_u.font.color.rgb = RGBColor(0x10, 0x2A, 0x43)

p_title = doc.add_paragraph()
p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_title.paragraph_format.space_before = Pt(48)
p_title.paragraph_format.space_after = Pt(18)
r_t = p_title.add_run("Solemne III: Sistema de Alerta Temprana de Mora en Tarjetas de Crédito mediante CRISP-DM y Dashboard Interactivo")
r_t.bold = True
r_t.font.size = Pt(18)
r_t.font.color.rgb = RGBColor(0x1E, 0x4E, 0x79)

p_meta = doc.add_paragraph()
p_meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_meta.paragraph_format.space_before = Pt(24)
r_m = p_meta.add_run(
    "Grupo: 03 (Semilla aleatoria = 3)\n"
    "Conjunto de datos: Default of Credit Card Clients (Repositorio UCI, ID 350)\n\n"
    "Integrantes:\n"
    "• [Nombre y Apellido Integrante 1]\n"
    "• [Nombre y Apellido Integrante 2]\n"
    "• [Nombre y Apellido Integrante 3]\n"
    "• [Nombre y Apellido Integrante 4]\n"
    "• [Nombre y Apellido Integrante 5]\n\n"
    "Enlace a la aplicación web (Streamlit): [Pegar URL pública sin credenciales]\n"
    "Enlace al repositorio GitHub: [Pegar URL del repositorio]\n"
    "Enlace a presentación grabada: [Pegar URL pública del video]\n\n"
    "Diciembre de 2026"
)
r_m.font.size = Pt(11)

doc.add_page_break()

# =============================================================================
# CUERPO EVALUABLE (Máximo 5 páginas)
# =============================================================================
add_heading_1("1. Comprensión del Problema (1.2 – 1.5)")
add_para(
    "El proyecto se sitúa en el Área de Riesgo Crediticio de un banco comercial emisor de tarjetas de crédito (caso Taiwán, 2005). "
    "El proceso consiste en monitorear mensualmente la cartera activa para anticipar qué clientes caerán en morosidad antes del cierre de facturación.",
    bold_prefix="Contexto (1.2): "
)
add_para(
    "El usuario principal es el Jefe de Riesgo Crediticio, quien requiere decidir a qué titulares aplicar medidas preventivas tempranas "
    "(recordatorio prioritario de pago, congelamiento preventivo de cupo o plan de cuotas) antes de concretarse el impago.",
    bold_prefix="Usuario y decisión (1.3): "
)
add_para(
    "¿Es posible predecir con anticipación qué clientes caerán en incumplimiento de pago el próximo mes (DEFAULT_NEXT_MONTH = 1) "
    "a partir de su perfil demográfico, cupo e historial de facturación y pagos de los últimos 6 meses mediante clasificación supervisada?",
    bold_prefix="Pregunta analítica (1.4): "
)
add_para(
    "Se fijaron antes de experimentar: Recall (Default = 1) ≥ 0,70 y ROC-AUC ≥ 0,75. En riesgo crediticio, omitir a un futuro moroso "
    "(falso negativo) genera pérdida directa de capital, mucho más costosa que emitir una alerta preventiva a un cliente cumplidor (falso positivo).",
    bold_prefix="Criterio de éxito previo (1.5): "
)

add_heading_1("2. Comprensión de los Datos (2.2 – 2.7)")
add_para(
    "Conjunto «Default of Credit Card Clients» (UCI ID 350, DOI: 10.24432/C55S3H, autor I-Cheng Yeh, datos de abril–octubre 2005). "
    "Contiene 30.000 registros y 24 variables más ID; cada fila representa a un cliente titular en octubre de 2005 y la variable objetivo "
    "binaria es DEFAULT_NEXT_MONTH (Cuaderno 1, celda 6). Según la documentación oficial de UCI, no contiene datos sintéticos (2.5): son registros reales.",
    bold_prefix="Ficha UCI y origen real (2.2, 2.5): "
)
add_para(
    "El dataset presenta 0 valores faltantes (Cuaderno 1, celda 8). Al excluir ID existen 35 perfiles duplicados exactos. "
    "El análisis IQR revela atípicos esperables en montos financieros (ej. BILL_AMT1: 8,00 %; PAY_AMT1: 9,15 %, Cuaderno 1, celda 9). "
    "La clase objetivo está desbalanceada: 23.364 No Default (77,88 %) y 6.636 Default (22,12 %). En EDUCATION aparecen códigos no documentados (0, 5, 6) "
    "y en MARRIAGE el código 0 (Cuaderno 1, celda 11). Los 4 gráficos exploratorios (Cuaderno 1, celda 13) confirman que los atrasos recientes (PAY_0 ≥ 2) "
    "elevan la tasa de mora por sobre el 50 % y que los morosos tienen cupos medianos menores.",
    bold_prefix="Calidad de datos y variables (2.3, 2.4): "
)
add_para(
    "(1) Antigüedad de los datos (2005) y contexto específico de Taiwán (moneda NT$); (2) ausencia de variables de ingreso mensual declarado o deuda externa; "
    "(3) códigos categóricos ambiguos en EDUCATION y MARRIAGE.",
    bold_prefix="Limitaciones (2.6): "
)
add_para(
    "Se extrajo una muestra estratificada del 80 % (24.000 registros) usando DEFAULT_NEXT_MONTH y semilla = 3 (Cuaderno 1, celda 15), "
    "preservando exactamente la proporción de clases (77,879 % No Default / 22,121 % Default).",
    bold_prefix="Muestra de trabajo 80 % (2.7): "
)

add_heading_1("3. Preparación de los Datos (3.2 – 3.6)")
add_table(
    ["Paso (Cuaderno 1, celda 17)", "Registros", "Variables", "Justificación"],
    [
        ["0. Muestra estratificada 80 %", "24.000", "25", "Muestra oficial del Grupo 03 (semilla = 3)."],
        ["1. Eliminar ID", "24.000", "24", "Identificador único sin valor predictivo."],
        ["2. Eliminar duplicados exactos", "23.985", "24", "Se remueven 15 perfiles idénticos para evitar fuga train/test."],
        ["3. Limpiar códigos categóricos", "23.985", "24", "Agrupar EDUCATION {0,5,6}->4 y MARRIAGE {0}->3 (Otros)."],
        ["4. Ingeniería con IA (celda 19)", "23.985", "28", "Se crean 4 atributos financieros derivados."],
    ],
)
add_para(
    "Sobre las 24 variables numéricas estandarizadas en entrenamiento se requieren 9 componentes para explicar ≥ 80 % de varianza (82,98 %, Cuaderno 1, celda 23). "
    "Se decide no aplicar PCA en el modelado final para preservar la interpretabilidad directa de las variables ante el Jefe de Riesgo.",
    bold_prefix="PCA (3.3): "
)
add_para(
    "Con asistencia de IA se crearon 4 variables: UTILIZATION_1 (BILL_AMT1/LIMIT_BAL), PAY_TO_BILL_1, MAX_DELAY (peor atraso en 6 meses) y NUM_DELAYED_MONTHS (Cuaderno 1, celda 19). "
    "Comparando HistGradientBoosting en prueba (Cuaderno 1, celda 30), estas variables elevaron el Recall de 0,6231 a 0,6313 y el ROC-AUC de 0,7793 a 0,7802; "
    "además, MAX_DELAY resultó la variable #1 más influyente del modelo (0,0847).",
    bold_prefix="Ingeniería con IA (3.4): "
)
add_para(
    "Se conservaron los atípicos financieros (representan clientes reales de alto cupo) y se usó class_weight='balanced' en lugar de SMOTE para no introducir registros sintéticos. "
    "No hubo modificaciones en la pregunta ni en los umbrales de éxito (3.6).",
    bold_prefix="Decisiones y cambios (3.5, 3.6): "
)

add_heading_1("4. Modelado y 5. Evaluación Técnica (4.2 – 5.3)")
add_para(
    "Clasificación binaria evaluada con Recall (Default=1), ROC-AUC y F1-score, usando partición estratificada 70/30 (16.789 entrenamiento / 7.196 prueba, celda 21) "
    "y validación cruzada estratificada k=5 (semilla = 3) para ajustar hiperparámetros (celda 28). "
    "Revisión de fuga (4.6): (1) No hay variables futuras (todo es previo a oct-2005); (2) StandardScaler y OneHotEncoder se ajustaron dentro de Pipeline solo en entrenamiento; "
    "(3) la celda 26 detectó 7 perfiles con atributos X idénticos entre train y test, verificando que corresponden a distinta etiqueta real (ruido irreducible, no duplicados de etiqueta).",
    bold_prefix="Validación y fuga (4.2, 4.3, 4.6): "
)
add_table(
    ["Modelo (Cuaderno 1, celda 28)", "Recall (1)", "Precision (1)", "F1 (1)", "ROC-AUC", "Accuracy"],
    [
        ["Línea Base: Dummy (Mayoritaria)", "0,0000", "0,0000", "0,0000", "0,5000", "0,7788"],
        ["Línea Base: Árbol (depth=3)", "0,6351", "0,4209", "0,5063", "0,7611", "0,7260"],
        ["Regresión Logística (C=0,1)", "0,6187", "0,4443", "0,5172", "0,7570", "0,7444"],
        ["Random Forest (n=250, depth=12, leaf=15)", "0,6162", "0,4723", "0,5348", "0,7790", "0,7628"],
        ["HistGradientBoosting (lr=0,03, depth=4, iter=250)", "0,6313", "0,4503", "0,5256", "0,7802", "0,7479"],
    ],
)
add_para(
    "Se elige HistGradientBoosting (Balanceado) por obtener el mayor ROC-AUC en prueba (0,7802) y mejor equilibrio con Recall (0,6313 a umbral 0,50). "
    "En la clase No Default (0) alcanza precisión 0,8817, recall 0,7810 y F1 0,8283 sobre 5.604 casos; en Default (1) sobre 1.592 casos obtiene 0,4503, 0,6313 y 0,5256 (Cuaderno 1, celda 32).",
    bold_prefix="Elección del modelo (5.2, 5.3): "
)

add_heading_1("6. Evaluación del Problema y 7. Propuesta de Aplicación (6.1 – 7.2)")
add_table(
    ["Criterio definido en 1.5", "Valor obtenido (umbral 0,50)", "Estado"],
    [
        ["ROC-AUC ≥ 0,75", "0,7802 (Cuaderno 1, celda 34)", "Sí cumple"],
        ["Recall (Default = 1) ≥ 0,70", "0,6313 (supera 0,70 al bajar umbral a 0,42 en dashboard)", "Parcialmente"],
    ],
)
add_para(
    "El modelo discrimina adecuadamente el riesgo global (ROC-AUC 0,7802), sustentado principalmente en MAX_DELAY (0,0847), PAY_0 (0,0192), UTILIZATION_1 (0,0091) y BILL_AMT1 (0,0089) "
    "(Cuaderno 1, celda 32). Sus principales limitaciones son la antigüedad de 2005, la falta de ingresos declarados y una precisión de 45,03 % en alertas que exige gestión de bajo costo.",
    bold_prefix="Evaluación en 3 dimensiones (6.2): "
)
add_para(
    "Con base en el hallazgo de que la mora se concentra en clientes con atrasos previos (Cuaderno 1, celda 13 y celda 32: MAX_DELAY y PAY_0), "
    "el Jefe de Riesgo Crediticio puede activar alertas preventivas (recordatorios SMS/email y bloqueo temporal de ampliaciones de cupo) usando el umbral ajustable del dashboard. "
    "Antes de automatizar, se recomienda ejecutar un piloto controlado de 3 meses sobre datos vigentes para validar estabilidad y costo operativo.",
    bold_prefix="Aplicación propuesta (7.1, 7.2): "
)

add_heading_1("8. Revisión Crítica con IA (8.3) y 9. Despliegue (9.1 – 9.6)")
add_table(
    ["Observación de la IA (detalle en Anexo B)", "Decisión", "Evidencia y cambio aplicado"],
    [
        ["1. Posible fuga por duplicados de perfil tras quitar ID.", "Aceptada", "Se detectaron 15 duplicados en muestra (celda 17) y 7 pares con distinta etiqueta (celda 26); se documentó explícitamente."],
        ["2. Recall 0,6313 bajo la meta 0,70 con umbral fijo 0,50.", "Aceptada", "Se mantuvo evaluación honesta a 0,50 y se incorporó un slider de umbral interactivo en el dashboard."],
        ["3. Reemplazar class_weight por SMOTE para subir Accuracy.", "Rechazada", "SMOTE genera datos sintéticos y distorsiona probabilidades reales; la meta del negocio prioriza Recall/AUC, no Accuracy."],
    ],
)
add_para(
    "Se desplegó una aplicación en Streamlit + Plotly (app.py) con URL pública sin credenciales, métricas sincronizadas con el cuaderno, "
    "4 controles interactivos (umbral de decisión, educación, rango de cupo y edad), predicción individual con velocímetro de riesgo, carga masiva CSV con validación de errores "
    "e instrucciones locales en README.md.",
    bold_prefix="Despliegue web (9.1 – 9.6): "
)

# =============================================================================
# ANEXOS (No cuentan en el límite de 5 páginas)
# =============================================================================
doc.add_page_break()
add_heading_1("Anexo A: Preguntas CRISP-DM 1.0 (Requisitos 1.1, 2.1, 3.1 y 4.1)")

add_heading_2("1.1 Fase Business Understanding")
add_bullet("Tarea: Determine Business Objectives — ¿Qué pérdida busca evitar el banco? Evitar pérdidas de capital por clientes que caen en mora sin alerta previa, priorizando la detección oportuna sobre las falsas alarmas.", bold_prefix="P1. ")
add_bullet("Tarea: Assess Situation — ¿Qué recursos y restricciones existen? Se cuenta con historial de 6 meses de facturación y pagos en Taiwán (2005), sin datos de ingresos ni deudas externas.", bold_prefix="P2. ")
add_bullet("Tarea: Determine Data Mining Goals — ¿Cómo se traduce el objetivo a analítica? Clasificación binaria supervisada evaluada con Recall ≥ 0,70 y ROC-AUC ≥ 0,75 sobre la clase Default = 1.", bold_prefix="P3. ")

add_heading_2("2.1 Fase Data Understanding")
add_bullet("Tarea: Collect Initial Data — ¿El conjunto es real y suficiente? Sí, 30.000 registros reales de UCI; se trabaja con muestra estratificada del 80 % (24.000) usando semilla = 3.", bold_prefix="P1. ")
add_bullet("Tarea: Explore Data — ¿Qué patrones iniciales destacan? El 22,12 % cae en mora y la tasa supera el 50 % cuando PAY_0 ≥ 2.", bold_prefix="P2. ")
add_bullet("Tarea: Verify Data Quality — ¿Existen faltantes, duplicados o códigos raros? Cero faltantes, 35 perfiles duplicados sin ID y códigos no documentados en EDUCATION (0,5,6) y MARRIAGE (0).", bold_prefix="P3. ")

add_heading_2("3.1 Fase Data Preparation")
add_bullet("Tarea: Clean Data — ¿Cómo se corrigen las anomalías detectadas? Eliminando ID, removiendo duplicados exactos en la muestra y agrupando códigos no documentados en «Otros».", bold_prefix="P1. ")
add_bullet("Tarea: Construct Data — ¿Qué variables derivadas aportan señal? Se crearon 4 atributos con IA (UTILIZATION_1, PAY_TO_BILL_1, MAX_DELAY, NUM_DELAYED_MONTHS), siendo MAX_DELAY el #1 del modelo.", bold_prefix="P2. ")
add_bullet("Tarea: Format Data — ¿Cómo se prepara la matriz para modelar sin fuga? Encapsulando StandardScaler y OneHotEncoder en un Pipeline ajustado exclusivamente sobre entrenamiento.", bold_prefix="P3. ")

add_heading_2("4.1 Fase Modeling")
add_bullet("Tarea: Select Modeling Techniques — ¿Qué modelos permiten comparar adecuadamente? Línea base (Dummy y Árbol depth=3) frente a Regresión Logística, Random Forest y HistGradientBoosting balanceados.", bold_prefix="P1. ")
add_bullet("Tarea: Generate Test Design — ¿Cómo se evita el sobreajuste? Partición estratificada 70/30 reservando prueba y validación cruzada k=5 (semilla = 3) en entrenamiento.", bold_prefix="P2. ")
add_bullet("Tarea: Assess Model — ¿Qué modelo ofrece mejor desempeño técnico? HistGradientBoosting (ROC-AUC = 0,7802 y Recall = 0,6313 a umbral 0,50).", bold_prefix="P3. ")

add_heading_1("Anexo B: Revisión Crítica con IA (Requisitos 8.1 y 8.2)")
add_para(
    "Herramienta: Asistente de IA (Gemini) | Fecha: 01 de diciembre de 2026.",
    bold_prefix="Registro (8.1): "
)
add_para(
    "«Revisa críticamente nuestro proyecto CRISP-DM sobre Default of Credit Card Clients (Grupo 03, semilla 3): "
    "muestra estratificada 80% (24.000), limpieza de duplicados y códigos, 4 variables nuevas, validación 70/30 + CV k=5 "
    "y HistGradientBoosting con ROC-AUC=0,7802 y Recall=0,6313 (meta 0,70). Evalúa en 3 párrafos: coherencia, utilidad y errores o riesgos.»",
    bold_prefix="Consulta completa (prompt): "
)
add_para(
    "El proyecto presenta una coherencia metodológica sólida entre el problema de riesgo crediticio, las métricas elegidas (Recall y ROC-AUC) "
    "y el tratamiento del desbalance mediante pesos de clase. La estratificación con semilla fija y el encapsulamiento del preprocesamiento en Pipeline "
    "respaldan la validez del flujo CRISP-DM.",
    bold_prefix="Respuesta IA — Párrafo 1 (Coherencia): "
)
add_para(
    "Desde la utilidad práctica, la creación de MAX_DELAY y UTILIZATION_1 aporta valor directo al Jefe de Riesgo Crediticio y el dashboard en Streamlit "
    "permite explorar umbrales y evaluar nuevos clientes en tiempo real, facilitando la toma de decisiones preventivas antes del cierre de ciclo.",
    bold_prefix="Respuesta IA — Párrafo 2 (Utilidad): "
)
add_para(
    "Como riesgos y errores potenciales, se debe verificar que no queden perfiles duplicados entre entrenamiento y prueba al excluir ID, "
    "explicar con transparencia que el Recall de 0,6313 a umbral 0,50 queda bajo la meta de 0,70 (requiriendo ajuste de umbral), "
    "y evitar técnicas como SMOTE si distorsionan la calibración de probabilidades.",
    bold_prefix="Respuesta IA — Párrafo 3 (Errores y riesgos): "
)

add_heading_1("Anexo C: Declaración de Contribuciones del Grupo 03")
add_table(
    ["Integrante", "Tareas realizadas en el proyecto"],
    [
        ["[Integrante 1]", "Comprensión del problema (CRISP-DM), ficha UCI y redacción del informe."],
        ["[Integrante 2]", "Análisis exploratorio de datos (EDA), gráficos y muestra estratificada 80 %."],
        ["[Integrante 3]", "Limpieza de datos, PCA e ingeniería de características con IA."],
        ["[Integrante 4]", "Modelado, validación cruzada k=5, evaluación técnica y revisión de fuga."],
        ["[Integrante 5]", "Desarrollo del dashboard en Streamlit + Plotly, despliegue web y demo grabada."],
    ],
)

output_path = "Informe_Solemne_III_Grupo_03.docx"
doc.save(output_path)
print(f"Informe generado exitosamente: {output_path}")
