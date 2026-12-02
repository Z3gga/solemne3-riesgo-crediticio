import os
import pandas as pd
import matplotlib.pyplot as plt
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

os.makedirs("assets", exist_ok=True)

NAVY = RGBColor(0x10, 0x2A, 0x43)
BLUE = RGBColor(0x1E, 0x4E, 0x79)
TEAL = RGBColor(0x2E, 0x86, 0xAB)
CORAL = RGBColor(0xD6, 0x40, 0x45)
LIGHT_BG = RGBColor(0xF4, 0xF7, 0xFA)
CARD_BORDER = RGBColor(0xD9, 0xE2, 0xEC)
TEXT_DARK = RGBColor(0x1F, 0x29, 0x33)
TEXT_MUTED = RGBColor(0x52, 0x60, 0x6D)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

# -----------------------------------------------------------------------------
# 1. Generar gráficos limpios desde models/
# -----------------------------------------------------------------------------
comp_df = pd.read_csv("models/model_comparison.csv").sort_values("ROC-AUC", ascending=True)
fig, ax = plt.subplots(figsize=(6.4, 3.8), dpi=200)
y_pos = range(len(comp_df))
h = 0.36
ax.barh([y + h/2 for y in y_pos], comp_df["ROC-AUC"], height=h, color="#1E4E79", label="ROC-AUC")
ax.barh([y - h/2 for y in y_pos], comp_df["Recall (Default=1)"], height=h, color="#D64045", label="Recall (Default=1)")
ax.axvline(0.75, color="#1E4E79", linestyle="--", linewidth=1, alpha=0.7)
ax.axvline(0.70, color="#D64045", linestyle=":", linewidth=1.2, alpha=0.8)
ax.set_yticks(list(y_pos))
ax.set_yticklabels(comp_df["Modelo"], fontsize=9)
ax.set_xlim(0, 0.92)
ax.set_xlabel("Puntaje en conjunto de prueba (umbral 0.50)", fontsize=9)
ax.set_title("Comparación de Modelos (Prueba: 7.196 registros)", fontsize=10.5, fontweight="bold", color="#102A43")
ax.legend(loc="lower right", fontsize=8.5)
ax.grid(axis="x", alpha=0.3)
plt.tight_layout()
plt.savefig("assets/model_comparison.png", dpi=200)
plt.close()

imp_df = pd.read_csv("models/feature_importance.csv").head(8).sort_values("Importancia (ROC-AUC)", ascending=True)
fig, ax = plt.subplots(figsize=(6.4, 3.8), dpi=200)
colors = ["#D64045" if v in ["MAX_DELAY", "UTILIZATION_1"] else "#2E86AB" for v in imp_df["Variable"]]
bars = ax.barh(imp_df["Variable"], imp_df["Importancia (ROC-AUC)"], color=colors)
for bar, val in zip(bars, imp_df["Importancia (ROC-AUC)"]):
    ax.text(val + 0.0015, bar.get_y() + bar.get_height()/2, f"{val:.4f}", va="center", fontsize=8.5, color="#1F2933")
ax.set_xlim(0, imp_df["Importancia (ROC-AUC)"].max() * 1.18)
ax.set_xlabel("Importancia por permutación (caída en ROC-AUC)", fontsize=9)
ax.set_title("Top 8 Variables Influyentes (rojo = creadas con IA)", fontsize=10.5, fontweight="bold", color="#102A43")
ax.grid(axis="x", alpha=0.3)
plt.tight_layout()
plt.savefig("assets/feature_importance.png", dpi=200)
plt.close()

# -----------------------------------------------------------------------------
# 2. Construir presentación 16:9
# -----------------------------------------------------------------------------
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank_layout = prs.slide_layouts[6]


def add_header(slide, title_text, tag_text):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.95))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.18), Inches(9.5), Inches(0.6))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = title_text
    r.font.name = "Calibri"
    r.font.size = Pt(24)
    r.font.bold = True
    r.font.color.rgb = WHITE

    tag = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(10.3), Inches(0.24), Inches(2.55), Inches(0.46))
    tag.fill.solid()
    tag.fill.fore_color.rgb = TEAL
    tag.line.fill.background()
    tf_t = tag.text_frame
    tf_t.word_wrap = True
    pt = tf_t.paragraphs[0]
    pt.alignment = PP_ALIGN.CENTER
    rt = pt.add_run()
    rt.text = tag_text
    rt.font.name = "Calibri"
    rt.font.size = Pt(12)
    rt.font.bold = True
    rt.font.color.rgb = WHITE


def add_card(slide, left, top, width, height, title, bullets, accent=TEAL):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.fill.solid()
    card.fill.fore_color.rgb = LIGHT_BG
    card.line.color.rgb = CARD_BORDER
    card.line.width = Pt(1)

    strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.08))
    strip.fill.solid()
    strip.fill.fore_color.rgb = accent
    strip.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.22), Inches(top + 0.18), Inches(width - 0.44), Inches(height - 0.3))
    tf = tb.text_frame
    tf.word_wrap = True

    p0 = tf.paragraphs[0]
    p0.space_after = Pt(6)
    r0 = p0.add_run()
    r0.text = title
    r0.font.name = "Calibri"
    r0.font.size = Pt(15)
    r0.font.bold = True
    r0.font.color.rgb = NAVY

    for b_bold, b_text in bullets:
        p = tf.add_paragraph()
        p.space_after = Pt(5)
        if b_bold:
            rb = p.add_run()
            rb.text = b_bold
            rb.font.name = "Calibri"
            rb.font.size = Pt(12.5)
            rb.font.bold = True
            rb.font.color.rgb = TEXT_DARK
        rt = p.add_run()
        rt.text = b_text
        rt.font.name = "Calibri"
        rt.font.size = Pt(12.5)
        rt.font.color.rgb = TEXT_DARK


def add_footer(slide, slide_num):
    tb = slide.shapes.add_textbox(Inches(0.55), Inches(7.05), Inches(12.2), Inches(0.32))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.RIGHT
    r = p.add_run()
    r.text = f"Grupo 03 (Semilla = 3) | Solemne III — Introducción a la Ciencia de Datos | {slide_num}/6"
    r.font.name = "Calibri"
    r.font.size = Pt(10)
    r.font.color.rgb = TEXT_MUTED


# === SLIDE 1: PORTADA ===
s1 = prs.slides.add_slide(blank_layout)
bg = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
bg.fill.solid()
bg.fill.fore_color.rgb = NAVY
bg.line.fill.background()

accent_bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.4), Inches(0.12), Inches(4.5))
accent_bar.fill.solid()
accent_bar.fill.fore_color.rgb = TEAL
accent_bar.line.fill.background()

tb1 = s1.shapes.add_textbox(Inches(1.2), Inches(1.4), Inches(11.0), Inches(4.6))
tf1 = tb1.text_frame
tf1.word_wrap = True

p = tf1.paragraphs[0]
p.space_after = Pt(10)
r = p.add_run()
r.text = "UNIVERSIDAD SAN SEBASTIÁN  |  SOLEMNE III"
r.font.name = "Calibri"
r.font.size = Pt(14)
r.font.bold = True
r.font.color.rgb = TEAL

p = tf1.add_paragraph()
p.space_after = Pt(14)
r = p.add_run()
r.text = "Sistema de Alerta Temprana de Mora en Tarjetas de Crédito"
r.font.name = "Calibri"
r.font.size = Pt(36)
r.font.bold = True
r.font.color.rgb = WHITE

p = tf1.add_paragraph()
p.space_after = Pt(22)
r = p.add_run()
r.text = "Proyecto CRISP-DM y Dashboard Interactivo en Streamlit + Plotly\nDataset: Default of Credit Card Clients (UCI ID 350)  |  Grupo 03 (Semilla = 3)"
r.font.name = "Calibri"
r.font.size = Pt(16)
r.font.color.rgb = RGBColor(0xD9, 0xE2, 0xEC)

p = tf1.add_paragraph()
r = p.add_run()
r.text = "Integrantes:  Nicolás Cifuentes  •  Joaquín Pizarro  •  Carlos Colmenares"
r.font.name = "Calibri"
r.font.size = Pt(15)
r.font.bold = True
r.font.color.rgb = WHITE

# === SLIDE 2: PROBLEMA Y CRITERIO DE ÉXITO ===
s2 = prs.slides.add_slide(blank_layout)
add_header(s2, "1. Comprensión del Problema y Criterio de Éxito", "Nicolás Cifuentes")
add_card(
    s2, 0.55, 1.35, 5.95, 2.55,
    "Contexto y Usuario",
    [
        ("• Organización: ", "Área de Riesgo Crediticio de banco emisor (Taiwán, 2005)."),
        ("• Usuario clave: ", "Jefe de Riesgo Crediticio."),
        ("• Decisión: ", "Activar alertas preventivas (recordatorio, ajuste de cupo o plan de cuotas) antes del cierre de ciclo."),
    ],
    accent=BLUE,
)
add_card(
    s2, 6.8, 1.35, 5.95, 2.55,
    "Pregunta Analítica (Clasificación)",
    [
        ("• Objetivo: ", "¿Es posible predecir qué clientes caerán en mora el próximo mes (DEFAULT_NEXT_MONTH = 1)?"),
        ("• Entradas: ", "Perfil demográfico, cupo e historial de facturación y pagos de los últimos 6 meses."),
    ],
    accent=TEAL,
)
add_card(
    s2, 0.55, 4.2, 12.2, 2.5,
    "Criterio de Éxito Fijado Antes de Modelar (Requisito 1.5)",
    [
        ("• Meta principal — Recall (Default = 1) ≥ 0,70: ", "No detectar a un cliente que caerá en mora (falso negativo) genera pérdida directa de capital, mucho mayor al costo de una alerta preventiva."),
        ("• Meta secundaria — ROC-AUC ≥ 0,75: ", "Asegura buena capacidad de discriminación global sobre una cartera desbalanceada (22,12 % mora)."),
    ],
    accent=CORAL,
)
add_footer(s2, 2)

# === SLIDE 3: DATOS, MUESTRA Y PREPARACIÓN ===
s3 = prs.slides.add_slide(blank_layout)
add_header(s3, "2. Datos, Muestra (80 %) y Preparación", "Nicolás Cifuentes")

steps_info = [
    ("30.000", "Dataset UCI Real\n(0 faltantes, no sintético)"),
    ("24.000", "Muestra Estratificada 80%\n(Semilla Grupo 03)"),
    ("23.985", "Limpia sin duplicados\n(Códigos 0,5,6 agrupados)"),
    ("16.789 / 7.196", "Train (70%) / Test (30%)\n(Estratificado, seed=3)"),
]
for idx, (big, desc) in enumerate(steps_info):
    x = 0.55 + idx * 3.12
    box = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(1.3), Inches(2.85), Inches(1.5))
    box.fill.solid()
    box.fill.fore_color.rgb = BLUE if idx < 3 else TEAL
    box.line.fill.background()
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = big
    r.font.name = "Calibri"
    r.font.size = Pt(22)
    r.font.bold = True
    r.font.color.rgb = WHITE
    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    r2 = p2.add_run()
    r2.text = desc
    r2.font.name = "Calibri"
    r2.font.size = Pt(11.5)
    r2.font.color.rgb = WHITE

add_card(
    s3, 0.55, 3.1, 5.95, 3.65,
    "Reducción de Dimensionalidad (PCA)",
    [
        ("• Resultado: ", "9 componentes explican el 82,98 % de la varianza acumulada (ajustado solo en Train)."),
        ("• Decisión: ", "No se usa PCA en el modelo final para preservar la interpretabilidad directa de variables de negocio."),
        ("• Calidad: ", "Atípicos financieros reales se conservan; desbalance tratado con class_weight='balanced'."),
    ],
    accent=BLUE,
)
add_card(
    s3, 6.8, 3.1, 5.95, 3.65,
    "Ingeniería de Características con IA (4 nuevas)",
    [
        ("• UTILIZATION_1: ", "Deuda facturada / Cupo asignado."),
        ("• PAY_TO_BILL_1: ", "Proporción de la deuda pagada en el último mes."),
        ("• MAX_DELAY: ", "Peor nivel de atraso en los últimos 6 meses."),
        ("• NUM_DELAYED_MONTHS: ", "Cantidad de meses con atraso (> 0)."),
        ("• Impacto: ", "Elevó Recall (0,6231 → 0,6313) y ROC-AUC (0,7793 → 0,7802)."),
    ],
    accent=CORAL,
)
add_footer(s3, 3)

# === SLIDE 4: MODELADO Y EVALUACIÓN TÉCNICA ===
s4 = prs.slides.add_slide(blank_layout)
add_header(s4, "3. Modelado, Validación y Resultados Técnicos", "Joaquín Pizarro")

s4.shapes.add_picture("assets/model_comparison.png", Inches(0.5), Inches(1.3), width=Inches(6.7))

add_card(
    s4, 7.45, 1.3, 5.3, 2.55,
    "Validación sin Fuga de Información",
    [
        ("• Esquema: ", "Partición 70/30 estratificada + CV k=5 (seed=3) en Train."),
        ("• Pipeline: ", "Escalado y One-Hot ajustados solo en Train."),
        ("• Transparencia: ", "7 perfiles con igual X y distinta etiqueta real (ruido irreducible, no fuga)."),
    ],
    accent=BLUE,
)
add_card(
    s4, 7.45, 4.05, 5.3, 2.7,
    "Modelo Ganador: HistGradientBoosting",
    [
        ("• ROC-AUC = 0,7802 ", "(supera la meta ≥ 0,75)."),
        ("• Recall = 0,6313 | Precision = 0,4503 ", "(umbral 0,50)."),
        ("• Ventaja: ", "Supera a Dummy (AUC 0,50), Árbol base (0,7611), Reg. Logística (0,7570) y Random Forest (0,7790)."),
    ],
    accent=CORAL,
)
add_footer(s4, 4)

# === SLIDE 5: HALLAZGO PRINCIPAL ===
s5 = prs.slides.add_slide(blank_layout)
add_header(s5, "4. Hallazgo Principal e Interpretación del Riesgo", "Joaquín Pizarro")

s5.shapes.add_picture("assets/feature_importance.png", Inches(0.5), Inches(1.3), width=Inches(6.7))

add_card(
    s5, 7.45, 1.3, 5.3, 2.65,
    "¿Qué explica la mora?",
    [
        ("• Predictor #1 — MAX_DELAY (0,0847): ", "Variable creada con IA; cuadruplica la importancia de PAY_0 (0,0192)."),
        ("• Predictor #3 — UTILIZATION_1 (0,0091): ", "Alta utilización del cupo combinada con atrasos previos dispara la mora sobre 50 %."),
    ],
    accent=CORAL,
)
add_card(
    s5, 7.45, 4.15, 5.3, 2.6,
    "Contraste con Criterio 1.5",
    [
        ("• ROC-AUC (0,7802): ", "Sí cumple (≥ 0,75)."),
        ("• Recall a umbral 0,50 (0,6313): ", "Parcial; al bajar el umbral operativo a 0,42 en el dashboard, supera el 70 % de Recall."),
    ],
    accent=TEAL,
)
add_footer(s5, 5)

# === SLIDE 6: DECISIÓN, LIMITACIONES Y DEMO ===
s6 = prs.slides.add_slide(blank_layout)
add_header(s6, "5. Propuesta de Aplicación y Limitaciones", "Joaquín → Carlos")

add_card(
    s6, 0.55, 1.35, 5.95, 4.05,
    "Propuesta de Aplicación para el Negocio",
    [
        ("• Responsable: ", "Jefe de Riesgo Crediticio."),
        ("• Acción: ", "Alertas preventivas tempranas (SMS/email prioritario, congelamiento de ampliaciones de cupo y plan de cuotas)."),
        ("• Validación previa: ", "Ejecutar un piloto controlado de 3 meses con cartera vigente antes de automatizar decisiones."),
    ],
    accent=TEAL,
)
add_card(
    s6, 6.8, 1.35, 5.95, 4.05,
    "Limitaciones del Estudio",
    [
        ("1. Antigüedad y contexto: ", "Datos de 2005 en Taiwán (NT$); hábitos crediticios actuales pueden variar."),
        ("2. Variables ausentes: ", "No incluye ingreso mensual declarado ni deuda en otras instituciones."),
        ("3. Precisión de alertas (45,03 %): ", "Exige aplicar medidas preventivas de bajo costo operativo."),
    ],
    accent=CORAL,
)

banner = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(5.7), Inches(12.2), Inches(1.05))
banner.fill.solid()
banner.fill.fore_color.rgb = NAVY
banner.line.fill.background()
tf_b = banner.text_frame
pb = tf_b.paragraphs[0]
pb.alignment = PP_ALIGN.CENTER
rb = pb.add_run()
rb.text = "A continuación: Demostración en vivo del Dashboard Interactivo (Streamlit + Plotly) — Carlos Colmenares"
rb.font.name = "Calibri"
rb.font.size = Pt(18)
rb.font.bold = True
rb.font.color.rgb = WHITE

add_footer(s6, 6)

prs.save("Presentacion_Solemne_III_Grupo_03.pptx")
print("Presentación generada: Presentacion_Solemne_III_Grupo_03.pptx")
