from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = Document()

for section in doc.sections:
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)

normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(11.5)
normal.paragraph_format.line_spacing = 1.15
normal.paragraph_format.space_after = Pt(5)

NAVY = RGBColor(0x10, 0x2A, 0x43)
BLUE = RGBColor(0x1E, 0x4E, 0x79)
TEAL = RGBColor(0x2E, 0x86, 0xAB)
CORAL = RGBColor(0xD6, 0x40, 0x45)
DARK = RGBColor(0x1F, 0x29, 0x33)


def add_title(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(18)
    r.font.color.rgb = NAVY


def add_speaker_header(text, color=BLUE):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(14)
    r.font.color.rgb = color


def add_slide_title(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(12)
    r.font.color.rgb = TEAL


def add_action(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(3)
    rb = p.add_run("En pantalla / Acción: ")
    rb.bold = True
    rb.font.color.rgb = CORAL
    rt = p.add_run(text)
    rt.italic = True
    rt.font.color.rgb = DARK


def add_speech(text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.5)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    r.font.color.rgb = DARK


add_title("Guion de Lectura — Presentación Grabada Solemne III (Grupo 03)")

p_sub = doc.add_paragraph()
p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_sub.paragraph_format.space_after = Pt(10)
r_s = p_sub.add_run(
    "Duración objetivo: ~8 min 30 s (límite máximo: 10 min)\n"
    "Nicolás Cifuentes (0:00–2:50)  •  Joaquín Pizarro (2:50–5:40)  •  Carlos Colmenares (5:40–8:30)"
)
r_s.font.size = Pt(10.5)
r_s.font.color.rgb = BLUE

# -----------------------------------------------------------------------------
# PARTE 1: NICOLÁS CIFUENTES
# -----------------------------------------------------------------------------
add_speaker_header("PARTE 1 — NICOLÁS CIFUENTES (Láminas 1 a 3 | 0:00 – 2:50)", BLUE)

add_slide_title("Lámina 1: Portada (0:00 – 0:25)")
add_action("Mostrar Lámina 1 de Presentacion_Solemne_III_Grupo_03.pptx.")
add_speech(
    "«Hola profesor, somos el Grupo 03, integrado por Nicolás Cifuentes, Joaquín Pizarro y Carlos Colmenares. "
    "En este video presentamos nuestro proyecto de Solemne III desarrollado bajo la metodología CRISP-DM, "
    "sobre el conjunto de datos Default of Credit Card Clients del repositorio UCI, utilizando la semilla aleatoria 3 correspondiente a nuestro grupo.»"
)

add_slide_title("Lámina 2: Comprensión del Problema y Criterio de Éxito (0:25 – 1:35)")
add_action("Pasar a Lámina 2.")
add_speech(
    "«Nuestro proyecto se ubica en el Área de Riesgo Crediticio de un banco emisor de tarjetas de crédito. "
    "El usuario directo de los resultados es el Jefe de Riesgo Crediticio, quien necesita decidir mensualmente a qué clientes "
    "aplicar medidas preventivas —como recordatorios prioritarios, ajuste preventivo de cupo o planes de cuotas— antes de que caigan en morosidad.\n\n"
    "Para ello formulamos la pregunta analítica mediante clasificación supervisada: ¿es posible predecir qué clientes caerán en incumplimiento "
    "el próximo mes (DEFAULT_NEXT_MONTH = 1) usando su perfil, cupo e historial de facturación y pagos de los últimos 6 meses?\n\n"
    "Antes de experimentar fijamos dos criterios de éxito: un Recall de la clase positiva mayor o igual a 0,70, ya que no detectar a un futuro moroso "
    "implica pérdida directa de capital, mucho más costosa que una falsa alarma; y un ROC-AUC mayor o igual a 0,75 para asegurar buena discriminación sobre una cartera desbalanceada.»"
)

add_slide_title("Lámina 3: Datos, Muestra (80 %) y Preparación (1:35 – 2:50)")
add_action("Pasar a Lámina 3.")
add_speech(
    "«Trabajamos con los 30.000 registros reales del dataset UCI, sin datos sintéticos y con cero valores faltantes. "
    "Siguiendo la pauta, extrajimos una muestra estratificada del 80 % (24.000 clientes) usando la semilla 3, preservando exactamente la proporción de 22,12 % de morosidad.\n\n"
    "En la limpieza eliminamos el identificador ID, removimos 15 perfiles duplicados exactos dentro de la muestra para evitar fuga de información "
    "—quedando 23.985 registros— y agrupamos los códigos no documentados de educación y estado civil en la categoría Otros. Luego dividimos en 70 % entrenamiento y 30 % prueba reservada.\n\n"
    "Probamos PCA sobre las variables numéricas estandarizadas y vimos que 9 componentes explican el 82,98 % de la varianza, pero decidimos no aplicarlo en el modelado final "
    "para que el Jefe de Riesgo conserve interpretabilidad directa sobre las variables de negocio. Finalmente, con ayuda de IA creamos 4 atributos derivados: "
    "UTILIZATION_1, PAY_TO_BILL_1, MAX_DELAY y NUM_DELAYED_MONTHS, que lograron elevar tanto el Recall como el ROC-AUC del modelo.»"
)

# -----------------------------------------------------------------------------
# PARTE 2: JOAQUÍN PIZARRO
# -----------------------------------------------------------------------------
add_speaker_header("PARTE 2 — JOAQUÍN PIZARRO (Láminas 4 a 6 | 2:50 – 5:40)", BLUE)

add_slide_title("Lámina 4: Modelado, Validación y Resultados Técnicos (2:50 – 3:55)")
add_action("Pasar a Lámina 4.")
add_speech(
    "«Para el modelado usamos una partición estratificada 70/30 (16.789 clientes en entrenamiento y 7.196 en prueba reservada) junto con validación cruzada estratificada k = 5 con semilla 3. "
    "Todo el escalado y codificación se encapsuló en un Pipeline ajustado únicamente en entrenamiento para evitar cualquier fuga de información; "
    "además verificamos que los 7 perfiles con atributos iguales entre entrenamiento y prueba corresponden a clientes reales con distinta etiqueta objetivo, es decir, ruido irreducible.\n\n"
    "En el gráfico comparamos dos líneas base —Dummy y un Árbol de profundidad 3— frente a Regresión Logística, Random Forest e HistGradientBoosting balanceado. "
    "Este último resultó ganador con un ROC-AUC de 0,7802, superando la meta de 0,75, y un Recall de 0,6313 al umbral estándar de 0,50.»"
)

add_slide_title("Lámina 5: Hallazgo Principal e Interpretación (3:55 – 4:50)")
add_action("Pasar a Lámina 5.")
add_speech(
    "«Al analizar la importancia por permutación en el conjunto de prueba, encontramos nuestro hallazgo principal: la variable MAX_DELAY —creada con ingeniería asistida por IA, "
    "que mide el peor atraso de los últimos 6 meses— es el predictor número 1 del modelo con una importancia de 0,0847, más de cuatro veces superior al estado de pago más reciente PAY_0 (0,0192), "
    "seguido por UTILIZATION_1 (0,0091).\n\n"
    "Respecto al criterio inicial, el modelo cumple el umbral de ROC-AUC ≥ 0,75 (0,7802) y cumple parcialmente el Recall al corte de 0,50 (0,6313), "
    "aunque como mostrará Carlos en el dashboard, al ajustar el umbral operativo a 0,42 se supera fácilmente el 70 % de detección.»"
)

add_slide_title("Lámina 6: Propuesta de Aplicación y Limitaciones (4:50 – 5:40)")
add_action("Pasar a Lámina 6.")
add_speech(
    "«En concreto, el Jefe de Riesgo Crediticio puede utilizar este sistema para activar alertas tempranas —como recordatorios SMS o congelamiento preventivo de ampliaciones de cupo— "
    "antes del cierre de ciclo. Antes de automatizar decisiones, recomendamos un piloto controlado de 3 meses sobre cartera vigente.\n\n"
    "Entre las principales limitaciones, los datos son de Taiwán en 2005, no incluyen ingresos mensuales declarados ni deudas en otras instituciones, "
    "y la precisión de las alertas es de 45,03 %, por lo que deben usarse acciones preventivas de bajo costo. Ahora doy el pase a Carlos Colmenares para la demostración en vivo del dashboard.»"
)

# -----------------------------------------------------------------------------
# PARTE 3: CARLOS COLMENARES
# -----------------------------------------------------------------------------
add_speaker_header("PARTE 3 — CARLOS COLMENARES (Dashboard en Vivo | 5:40 – 8:30)", CORAL)

add_slide_title("Paso 1: Resultados del Modelo y Control de Umbral (5:40 – 6:35)")
add_action("Compartir la URL pública de Streamlit en la pestaña 'Resultados del Modelo'. Mostrar KPIs a 0.50 y luego MOVER el slider '1. Umbral de decisión' de 0.50 a 0.42.")
add_speech(
    "«Gracias Joaquín. Aquí estamos viendo el dashboard desplegado en Streamlit + Plotly. Con el umbral estándar de 0,50, el modelo logra un ROC-AUC de 0,7802 y un Recall de 0,6313.\n\n"
    "Si el Jefe de Riesgo necesita priorizar la captura de morosos, basta con bajar el umbral en el panel lateral —por ejemplo a 0,42— y vemos en tiempo real cómo el Recall sube por encima de 0,70, "
    "aumentan los Morosos Capturados en la Matriz de Confusión y en el gráfico de Trade-off se aprecia exactamente el punto de equilibrio entre sensibilidad y precisión.»"
)

add_slide_title("Paso 2: Filtros de Segmento y Exploración de Cartera (6:35 – 7:25)")
add_action("En la barra lateral, cambiar '2. Nivel Educativo' a 'Universidad' y luego hacer clic en la pestaña 'Exploración de Cartera'. Mostrar los 4 gráficos (bajar hasta el Mapa de Calor).")
add_speech(
    "«También podemos segmentar la cartera desde la barra lateral, por ejemplo filtrando por nivel educativo Universidad, y todos los indicadores se actualizan automáticamente.\n\n"
    "En la pestaña Exploración de Cartera vemos la distribución de probabilidades predichas separando pagadores y morosos, la Curva ROC del segmento, "
    "la comparación de mora real versus predicha según PAY_0, y este Mapa de Calor de Riesgo, donde se confirma claramente que los clientes con peor atraso MAX_DELAY ≥ 2 "
    "y alta utilización del cupo concentran tasas de mora superiores al 50 %.»"
)

add_slide_title("Paso 3: Ingreso de Nuevo Cliente y Manejo de Errores (7:25 – 8:30)")
add_action("Ir a la pestaña 'Evaluar Nuevo Cliente / CSV'. Cambiar LIMIT_BAL=100000, PAY_0=2, PAY_2=2, BILL_AMT1=90000 y presionar 'Predecir Riesgo de Incumplimiento'.")
add_speech(
    "«Finalmente, en la pestaña Evaluar Nuevo Cliente, el usuario puede cargar un archivo CSV masivo o ingresar un cliente manualmente. "
    "Por ejemplo, simulamos un cliente con cupo de 100.000, deuda de 90.000 y dos meses de atraso reciente (PAY_0 = 2).\n\n"
    "Al predecir, el dashboard calcula automáticamente las 4 variables derivadas (UTILIZATION_1 = 0,90 y MAX_DELAY = 2), muestra en el velocímetro la probabilidad de incumplimiento por sobre el umbral, "
    "clasifica al cliente como 1 — Riesgo de Mora y entrega la recomendación preventiva para el Jefe de Riesgo. Además, la aplicación valida errores de rango, columnas faltantes o nulos en CSV "
    "mostrando mensajes claros sin dejar de funcionar. Con esto cerramos nuestra presentación, muchas gracias.»"
)

doc.save("Guion_Video_Grupo_03.docx")
print("Guion Word generado: Guion_Video_Grupo_03.docx")
