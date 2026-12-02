# Guion de Presentación Grabada — Solemne III (Grupo 03)

- **Duración total objetivo:** ~8 min 30 s *(límite máximo estricto: 10 min)*.
- **Distribución:**
  - **Nicolás Cifuentes** (Láminas 1, 2 y 3): `0:00 – 2:50` (~2 min 50 s)
  - **Joaquín Pizarro** (Láminas 4, 5 y 6): `2:50 – 5:40` (~2 min 50 s)
  - **Carlos Colmenares** (Dashboard en vivo): `5:40 – 8:30` (~2 min 50 s)

---

## Parte 1 — Nicolás Cifuentes (Láminas 1 a 3)

### Lámina 1: Portada *(0:00 – 0:25)*
> «Hola profesor, somos el **Grupo 03**, integrado por **Nicolás Cifuentes**, **Joaquín Pizarro** y **Carlos Colmenares**. En este video presentamos nuestro proyecto de **Solemne III** desarrollado bajo la metodología **CRISP-DM**, sobre el conjunto de datos *Default of Credit Card Clients* del repositorio UCI, utilizando la semilla aleatoria `3` correspondiente a nuestro grupo.»

### Lámina 2: Comprensión del Problema y Criterio de Éxito *(0:25 – 1:35)*
> «Nuestro proyecto se ubica en el **Área de Riesgo Crediticio** de un banco emisor de tarjetas de crédito. El usuario directo de los resultados es el **Jefe de Riesgo Crediticio**, quien necesita decidir mensualmente a qué clientes aplicar medidas preventivas —como recordatorios prioritarios, ajuste preventivo de cupo o planes de cuotas— antes de que caigan en morosidad.
>
> Para ello formulamos la pregunta analítica mediante **clasificación supervisada**: *¿es posible predecir qué clientes caerán en incumplimiento el próximo mes (`DEFAULT_NEXT_MONTH = 1`) usando su perfil, cupo e historial de facturación y pagos de los últimos 6 meses?*
>
> Antes de experimentar fijamos dos criterios de éxito: un **Recall de la clase positiva mayor o igual a 0,70**, ya que no detectar a un futuro moroso implica pérdida directa de capital, mucho más costosa que una falsa alarma; y un **ROC-AUC mayor o igual a 0,75** para asegurar buena discriminación sobre una cartera desbalanceada.»

### Lámina 3: Datos, Muestra (80 %) y Preparación *(1:35 – 2:50)*
> «Trabajamos con los 30.000 registros reales del dataset UCI, sin datos sintéticos y con cero valores faltantes. Siguiendo la pauta, extrajimos una **muestra estratificada del 80 %** (24.000 clientes) usando la semilla `3`, preservando exactamente la proporción de 22,12 % de morosidad.
>
> En la limpieza eliminamos el identificador `ID`, removimos 15 perfiles duplicados exactos dentro de la muestra para evitar fuga de información —quedando 23.985 registros— y agrupamos los códigos no documentados de educación y estado civil en la categoría "Otros". Luego dividimos en 70 % entrenamiento y 30 % prueba reservada.
>
> Probamos **PCA** sobre las variables numéricas estandarizadas y vimos que 9 componentes explican el 82,98 % de la varianza, pero decidimos **no aplicarlo** en el modelado final para que el Jefe de Riesgo conserve interpretabilidad directa sobre las variables de negocio. Finalmente, con ayuda de IA creamos **4 atributos derivados**: `UTILIZATION_1`, `PAY_TO_BILL_1`, `MAX_DELAY` y `NUM_DELAYED_MONTHS`, que lograron elevar tanto el Recall como el ROC-AUC del modelo.»

---

## Parte 2 — Joaquín Pizarro (Láminas 4 a 6)

### Lámina 4: Modelado, Validación y Resultados Técnicos *(2:50 – 3:55)*
> «Para el modelado usamos una partición estratificada **70/30** (16.789 clientes en entrenamiento y 7.196 en prueba reservada) junto con validación cruzada estratificada **k = 5** con semilla `3`. Todo el escalado y codificación se encapsuló en un `Pipeline` ajustado únicamente en entrenamiento para evitar cualquier fuga de información; además verificamos que los 7 perfiles con atributos iguales entre entrenamiento y prueba corresponden a clientes reales con distinta etiqueta objetivo, es decir, ruido irreducible.
>
> En el gráfico comparamos dos líneas base —`Dummy` y un `Árbol` de profundidad 3— frente a Regresión Logística, Random Forest e **HistGradientBoosting balanceado**. Este último resultó ganador con un **ROC-AUC de 0,7802**, superando la meta de 0,75, y un **Recall de 0,6313** al umbral estándar de 0,50.»

### Lámina 5: Hallazgo Principal e Interpretación *(3:55 – 4:50)*
> «Al analizar la importancia por permutación en el conjunto de prueba, encontramos nuestro hallazgo principal: la variable **`MAX_DELAY`** —creada con ingeniería asistida por IA, que mide el peor atraso de los últimos 6 meses— es el predictor número 1 del modelo con una importancia de `0,0847`, más de cuatro veces superior al estado de pago más reciente `PAY_0` (`0,0192`), seguido por `UTILIZATION_1` (`0,0091`).
>
> Respecto al criterio inicial, el modelo **cumple** el umbral de `ROC-AUC ≥ 0,75` (`0,7802`) y cumple **parcialmente** el `Recall` al corte de `0,50` (`0,6313`), aunque como mostrará Carlos en el dashboard, al ajustar el umbral operativo a `0,42` se supera fácilmente el 70 % de detección.»

### Lámina 6: Propuesta de Aplicación y Limitaciones *(4:50 – 5:40)*
> «En concreto, el **Jefe de Riesgo Crediticio** puede utilizar este sistema para activar alertas tempranas —como recordatorios SMS o congelamiento preventivo de ampliaciones de cupo— antes del cierre de ciclo. Antes de automatizar decisiones, recomendamos un **piloto controlado de 3 meses** sobre cartera vigente.
>
> Entre las principales **limitaciones**, los datos son de Taiwán en 2005, no incluyen ingresos mensuales declarados ni deudas en otras instituciones, y la precisión de las alertas es de `45,03 %`, por lo que deben usarse acciones preventivas de bajo costo. Ahora doy el pase a **Carlos Colmenares** para la demostración en vivo del dashboard.»

---

## Parte 3 — Carlos Colmenares (Demostración en vivo del Dashboard) *(5:40 – 8:30)*

*(Antes de hablar, tener abierta la **URL pública de Streamlit** en la pestaña `📊 Resultados del Modelo` con los controles por defecto: Umbral `0.50`, Educación `Todos`, Cupo completo y Edad completa).*

### Paso 1: Resultados y efecto del control de Umbral *(5:40 – 6:35)*
- **Acción en pantalla:** Mostrar los KPIs superiores a umbral `0,50` (`Recall = 0.6313`, `ROC-AUC = 0.7802`). Luego **mover el slider izquierdo "1. Umbral de decisión" de `0.50` a `0.42`**.
> «Gracias Joaquín. Aquí estamos viendo el dashboard desplegado en **Streamlit + Plotly**. Con el umbral estándar de `0,50`, el modelo logra un ROC-AUC de `0,7802` y un Recall de `0,6313`.
>
> Si el Jefe de Riesgo necesita priorizar la captura de morosos, basta con bajar el umbral en el panel lateral —por ejemplo a **`0,42`**— y vemos en tiempo real cómo el **Recall sube por encima de 0,70**, aumentan los *Morosos Capturados (VP)* en la Matriz de Confusión y en el gráfico de **Trade-off** se aprecia exactamente el punto de equilibrio entre sensibilidad y precisión.»

### Paso 2: Filtros de segmento y Exploración de Cartera *(6:35 – 7:25)*
- **Acción en pantalla:** Cambiar el filtro **"2. Nivel Educativo"** a `Universidad` (o mover el rango de cupo) para mostrar que todo se recalcula, y luego pasar a la pestaña **`🔍 Exploración de Cartera`**.
> «También podemos segmentar la cartera desde la barra lateral, por ejemplo filtrando por nivel educativo `Universidad`, y todos los indicadores se actualizan automáticamente.
>
> En la pestaña **Exploración de Cartera** vemos la distribución de probabilidades predichas separando pagadores y morosos, la **Curva ROC** del segmento, la comparación de mora real versus predicha según `PAY_0`, y este **Mapa de Calor de Riesgo**, donde se confirma claramente que los clientes con peor atraso `MAX_DELAY ≥ 2` y alta utilización del cupo concentran tasas de mora superiores al 50 %.»

### Paso 3: Ingreso de un nuevo cliente y manejo de errores *(7:25 – 8:30)*
- **Acción en pantalla:** Ir a la pestaña **`🧪 Evaluar Nuevo Cliente / CSV`**. En el formulario individual, cambiar:
  - `LIMIT_BAL` = `100000`
  - `PAY_0` = `2` y `PAY_2` = `2`
  - `BILL_AMT1` = `90000`
  Hacer clic en **`Predecir Riesgo de Incumplimiento`**.
> «Finalmente, en la pestaña **Evaluar Nuevo Cliente**, el usuario puede cargar un archivo CSV masivo o ingresar un cliente manualmente. Por ejemplo, simulamos un cliente con cupo de 100.000, deuda de 90.000 y dos meses de atraso reciente (`PAY_0 = 2`).
>
> Al predecir, el dashboard calcula automáticamente las 4 variables derivadas (`UTILIZATION_1` = 0,90 y `MAX_DELAY` = 2), muestra en el velocímetro la probabilidad de incumplimiento por sobre el umbral, clasifica al cliente como **1 — Riesgo de Mora** y entrega la recomendación preventiva para el Jefe de Riesgo. Además, la aplicación valida errores de rango, columnas faltantes o nulos en CSV mostrando mensajes claros sin dejar de funcionar. Con esto cerramos nuestra presentación, muchas gracias.»
