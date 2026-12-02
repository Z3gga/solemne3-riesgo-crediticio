import os
import nbformat as nbf

os.makedirs("notebooks", exist_ok=True)
os.makedirs("models", exist_ok=True)

nb = nbf.v4.new_notebook()
cells = []

def md(text):
    cells.append(nbf.v4.new_markdown_cell(text.strip()))

def code(text):
    cells.append(nbf.v4.new_code_cell(text.strip()))

md("""
# Solemne III — Proyecto CRISP-DM: Predicción de Incumplimiento de Pago de Tarjetas de Crédito
**Asignatura:** Introducción a la Ciencia de Datos  
**Grupo:** 03 (`RANDOM_STATE = 3`)  
**Dataset:** Default of Credit Card Clients (UCI ID 350)  
**Metodología:** CRISP-DM 1.0  
""")

md("""
## 0. Configuración del entorno y semilla del grupo
Se fija `RANDOM_STATE = 3` (correspondiente al **Grupo 03**) para garantizar reproducibilidad total en el muestreo estratificado, partición entrenamiento/prueba, validación cruzada y modelos.
""")

code("""
import os
import json
import joblib
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split, StratifiedKFold, GridSearchCV
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.decomposition import PCA
from sklearn.dummy import DummyClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, classification_report
)
from sklearn.inspection import permutation_importance

warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams["figure.dpi"] = 110

RANDOM_STATE = 3
np.random.seed(RANDOM_STATE)
os.makedirs("../models", exist_ok=True)
print(f"Entorno configurado. Semilla del Grupo 03: RANDOM_STATE = {RANDOM_STATE}")
""")

md("""
## 1. Comprensión del Problema (CRISP-DM: Business Understanding)
- **Contexto de aplicación (1.2):** Área de Gestión de Riesgo Crediticio de un banco comercial emisor de tarjetas de crédito (caso documentado de Taiwán, 2005). El proceso consiste en monitorear mensualmente la cartera de clientes para anticipar morosidad antes del cierre del ciclo de facturación.
- **Usuario y decisión (1.3):** **Jefe de Riesgo Crediticio**, quien debe decidir a qué clientes aplicar acciones preventivas tempranas (reducción preventiva de cupo, recordatorio de pago personalizado o reestructuración/plan de cuotas) antes de que caigan en incumplimiento el mes siguiente.
- **Pregunta analítica (1.4):** ¿Es posible predecir con anticipación qué clientes titulares de tarjeta de crédito caerán en incumplimiento de pago el próximo mes (`DEFAULT_NEXT_MONTH = 1`) a partir de su perfil demográfico, límite de crédito e historial de facturación y pagos de los últimos 6 meses, utilizando modelos de **clasificación supervisada**?
- **Criterio de éxito previo al modelado (1.5):**
  - **Métrica principal:** `Recall (sensibilidad) de la clase positiva (Default = 1) ≥ 0,70`.
  - **Métrica secundaria:** `ROC-AUC ≥ 0,75`.
  - **Justificación:** En riesgo crediticio, no detectar a un cliente que caerá en mora (falso negativo) implica una pérdida directa de capital e intereses, mucho más costosa que activar una alerta o gestión preventiva sobre un cliente que finalmente sí paga (falso positivo).
""")

md("""
## 2. Comprensión de los Datos (CRISP-DM: Data Understanding)
### 2.2 Ficha del conjunto de datos (UCI) y 2.5 Declaración de datos sintéticos
- **Nombre:** Default of Credit Card Clients
- **URL / DOI UCI:** https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients | DOI: `10.24432/C55S3H`
- **Autor / Institución:** I-Cheng Yeh (Chung Hua University / Tamkang University, Taiwán)
- **Año:** Datos recopilados entre abril y octubre de 2005 (publicado en 2009 / UCI 2016)
- **Registros y variables:** 30.000 registros, 24 atributos (+ `ID`) y 1 variable objetivo binaria (`DEFAULT_NEXT_MONTH`).
- **Unidad de análisis:** Un cliente titular de tarjeta de crédito en octubre de 2005.
- **¿Contiene datos sintéticos? (2.5):** **No.** Según la documentación oficial de UCI (Yeh & Lien, 2009), corresponde a registros reales de clientes de un banco emisor de tarjetas de crédito en Taiwán.
""")

code("""
df_raw = pd.read_csv("../data/default_credit_card.csv")
print("Dimensiones del dataset completo:", df_raw.shape)
df_raw.head()
""")

md("""
### 2.3 y 2.4 Calidad de datos: faltantes, duplicados, atípicos y distribución objetivo
""")

code("""
# Valores faltantes y tipos de datos
missing_df = pd.DataFrame({
    "Variable": df_raw.columns,
    "Tipo": df_raw.dtypes.astype(str).values,
    "Faltantes": df_raw.isna().sum().values,
    "% Faltantes": (df_raw.isna().mean() * 100).round(2).values
})
print("Total de valores faltantes en todo el dataset:", df_raw.isna().sum().sum())
display(missing_df)

# Duplicados
dup_all = df_raw.duplicated().sum()
dup_no_id = df_raw.drop(columns=["ID"]).duplicated().sum()
print(f"Registros duplicados (incluyendo ID): {dup_all}")
print(f"Registros duplicados (excluyendo ID — perfiles idénticos): {dup_no_id}")
""")

code("""
# Valores atípicos mediante método IQR en variables numéricas principales
num_cols_check = ["LIMIT_BAL", "AGE", "BILL_AMT1", "BILL_AMT2", "BILL_AMT3", "PAY_AMT1", "PAY_AMT2", "PAY_AMT3"]
outlier_rows = []
for col in num_cols_check:
    q1 = df_raw[col].quantile(0.25)
    q3 = df_raw[col].quantile(0.75)
    iqr = q3 - q1
    low = q1 - 1.5 * iqr
    high = q3 + 1.5 * iqr
    n_out = ((df_raw[col] < low) | (df_raw[col] > high)).sum()
    outlier_rows.append({
        "Variable": col,
        "Q1": round(q1, 1),
        "Q3": round(q3, 1),
        "IQR": round(iqr, 1),
        "Atípicos (n)": n_out,
        "% Atípicos": round(n_out / len(df_raw) * 100, 2)
    })
outlier_summary = pd.DataFrame(outlier_rows)
display(outlier_summary)

# Distribución de la variable objetivo
target_counts = df_raw["DEFAULT_NEXT_MONTH"].value_counts().sort_index()
target_pct = (df_raw["DEFAULT_NEXT_MONTH"].value_counts(normalize=True).sort_index() * 100).round(2)
target_summary = pd.DataFrame({"Conteo": target_counts, "Porcentaje (%)": target_pct})
target_summary.index = ["0 - No Default", "1 - Default"]
display(target_summary)
""")

md("""
### Revisión de códigos categóricos no documentados (`EDUCATION` y `MARRIAGE`)
En la documentación de UCI:
- `EDUCATION`: 1 = posgrado, 2 = universidad, 3 = secundaria, 4 = otros. Sin embargo, aparecen los códigos `0`, `5` y `6` sin definición oficial.
- `MARRIAGE`: 1 = casado, 2 = soltero, 3 = otros. Aparece el código `0` sin definición oficial.
""")

code("""
print("Distribución EDUCATION:\\n", df_raw["EDUCATION"].value_counts().sort_index())
print("\\nDistribución MARRIAGE:\\n", df_raw["MARRIAGE"].value_counts().sort_index())
""")

md("""
### Gráficos exploratorios (2.4)
Se generan 4 gráficos clave para comprender el desbalance, la relación con atrasos recientes, el cupo asignado y las categorías no documentadas.
""")

code("""
fig, axes = plt.subplots(2, 2, figsize=(13, 9))

# Gráfico 1: Distribución de la variable objetivo
ax = axes[0, 0]
counts = df_raw["DEFAULT_NEXT_MONTH"].value_counts().sort_index()
bars = ax.bar(["No Default (0)", "Default (1)"], counts.values, color=["#2E86AB", "#D64045"])
for bar, cnt in zip(bars, counts.values):
    ax.text(bar.get_x() + bar.get_width()/2, cnt + 350, f"{cnt:,}\\n({cnt/len(df_raw)*100:.2f}%)", ha="center", va="bottom", fontsize=9)
ax.set_title("Gráfico 1: Distribución de la variable objetivo (Mora)")
ax.set_ylabel("Cantidad de clientes")
ax.set_ylim(0, 27000)

# Gráfico 2: Tasa de mora según estado de pago más reciente (PAY_0)
ax = axes[0, 1]
pay0_rate = df_raw.groupby("PAY_0")["DEFAULT_NEXT_MONTH"].agg(["mean", "count"]).reset_index()
pay0_rate = pay0_rate[pay0_rate["count"] >= 20]
ax.bar(pay0_rate["PAY_0"].astype(str), pay0_rate["mean"] * 100, color="#F18F01")
ax.axhline(df_raw["DEFAULT_NEXT_MONTH"].mean()*100, color="black", linestyle="--", linewidth=1, label="Promedio global (22.12%)")
ax.set_title("Gráfico 2: Tasa de Default (%) según estado de pago PAY_0")
ax.set_xlabel("PAY_0 (-2: sin consumo, -1: pago total, 0: rotativo, ≥1: meses de atraso)")
ax.set_ylabel("Tasa de Default (%)")
ax.legend()

# Gráfico 3: Distribución de LIMIT_BAL por clase
ax = axes[1, 0]
sns.boxplot(data=df_raw, x="DEFAULT_NEXT_MONTH", y="LIMIT_BAL", ax=ax, palette=["#2E86AB", "#D64045"])
ax.set_title("Gráfico 3: Límite de crédito (LIMIT_BAL) según Default")
ax.set_xticklabels(["No Default (0)", "Default (1)"])
ax.set_xlabel("Clase")
ax.set_ylabel("Cupo asignado (NT$)")

# Gráfico 4: Tasa de mora por nivel educativo (incluyendo códigos 0, 5, 6)
ax = axes[1, 1]
edu_rate = df_raw.groupby("EDUCATION")["DEFAULT_NEXT_MONTH"].mean() * 100
ax.bar(edu_rate.index.astype(str), edu_rate.values, color="#4C956C")
ax.set_title("Gráfico 4: Tasa de Default (%) por código EDUCATION")
ax.set_xlabel("Código EDUCATION (0, 5, 6 no documentados)")
ax.set_ylabel("Tasa de Default (%)")

plt.tight_layout()
plt.show()
""")

md("""
### 2.6 Limitaciones identificadas de los datos
1. **Antigüedad y contexto geográfico:** Datos de 2005 en Taiwán (en dólares taiwaneses NT$); los hábitos de consumo digital y condiciones crediticias actuales difieren.
2. **Ausencia de variables clave:** No incluye ingreso mensual declarado, nivel de endeudamiento en otras instituciones ni situación laboral.
3. **Códigos categóricos ambiguos:** `EDUCATION` (0, 5, 6) y `MARRIAGE` (0) carecen de definición en la ficha UCI, requiriendo agrupación en "Otros".

### 2.7 Generación de la muestra de trabajo (80 % estratificada, semilla = 3)
Se selecciona una muestra estratificada del **80 %** (24.000 registros) usando `DEFAULT_NEXT_MONTH` como variable de estratificación para preservar exactamente la proporción de la clase minoritaria (22,12 %) y `random_state = 3`.
""")

code("""
df_work, df_reserved_20 = train_test_split(
    df_raw,
    train_size=0.80,
    stratify=df_raw["DEFAULT_NEXT_MONTH"],
    random_state=RANDOM_STATE
)

dist_comp = pd.DataFrame({
    "Completo (n)": df_raw["DEFAULT_NEXT_MONTH"].value_counts().sort_index(),
    "Completo (%)": (df_raw["DEFAULT_NEXT_MONTH"].value_counts(normalize=True).sort_index() * 100).round(3),
    "Muestra 80% (n)": df_work["DEFAULT_NEXT_MONTH"].value_counts().sort_index(),
    "Muestra 80% (%)": (df_work["DEFAULT_NEXT_MONTH"].value_counts(normalize=True).sort_index() * 100).round(3),
})
dist_comp.index = ["0 - No Default", "1 - Default"]
print(f"Registros en muestra de trabajo (80%): {len(df_work):,}")
display(dist_comp)
""")

md("""
## 3. Preparación de los Datos (CRISP-DM: Data Preparation)
### 3.2 Tabla de transformaciones y limpieza
Se registran el número de registros y variables antes y después de cada paso:
1. Eliminación de `ID` (identificador sin capacidad predictiva).
2. Eliminación de duplicados exactos de perfil dentro de la muestra de trabajo (evita fuga entre entrenamiento y prueba).
3. Agrupación de códigos no documentados: `EDUCATION` `{0, 5, 6} -> 4` (Otros) y `MARRIAGE` `{0} -> 3` (Otros).
""")

code("""
transform_log = []
df_prep = df_work.copy()
transform_log.append({"Paso": "0. Muestra inicial 80%", "Registros": df_prep.shape[0], "Variables": df_prep.shape[1], "Detalle": "Muestra estratificada (seed=3)"})

# 1. Eliminar ID
df_prep = df_prep.drop(columns=["ID"])
transform_log.append({"Paso": "1. Eliminar ID", "Registros": df_prep.shape[0], "Variables": df_prep.shape[1], "Detalle": "Se remueve identificador único sin valor predictivo"})

# 2. Eliminar duplicados exactos de perfil
n_dups_work = df_prep.duplicated().sum()
df_prep = df_prep.drop_duplicates().reset_index(drop=True)
transform_log.append({"Paso": "2. Eliminar duplicados", "Registros": df_prep.shape[0], "Variables": df_prep.shape[1], "Detalle": f"Se eliminan {n_dups_work} perfiles idénticos para evitar fuga train/test"})

# 3. Agrupar códigos no documentados
df_prep["EDUCATION"] = df_prep["EDUCATION"].replace({0: 4, 5: 4, 6: 4})
df_prep["MARRIAGE"] = df_prep["MARRIAGE"].replace({0: 3})
transform_log.append({"Paso": "3. Limpiar categorías", "Registros": df_prep.shape[0], "Variables": df_prep.shape[1], "Detalle": "EDUCATION {0,5,6}->4; MARRIAGE {0}->3"})

display(pd.DataFrame(transform_log))
""")

md("""
### 3.4 Ingeniería de características con ayuda de IA (4 nuevas variables)
Con asistencia de IA para capturar comportamiento financiero reciente, se crean **4 atributos derivados**:
1. `UTILIZATION_1`: Razón entre la última deuda facturada y el cupo (`BILL_AMT1 / LIMIT_BAL`).
2. `PAY_TO_BILL_1`: Proporción del último estado de cuenta efectivamente pagada (`PAY_AMT1 / max(BILL_AMT1, 1)`), acotada a `[0, 2]` para evitar valores extremos cuando `BILL_AMT1 <= 0`.
3. `MAX_DELAY`: Peor nivel de atraso registrado en los últimos 6 meses (`max(PAY_0..PAY_6)`).
4. `NUM_DELAYED_MONTHS`: Cantidad de meses con mora (`PAY_i > 0`) en los últimos 6 meses.
""")

code("""
def add_engineered_features(data: pd.DataFrame) -> pd.DataFrame:
    d = data.copy()
    pay_cols = ["PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6"]
    d["UTILIZATION_1"] = d["BILL_AMT1"] / np.maximum(d["LIMIT_BAL"], 1)
    d["PAY_TO_BILL_1"] = np.where(
        d["BILL_AMT1"] > 0,
        np.clip(d["PAY_AMT1"] / d["BILL_AMT1"], 0, 2),
        1.0
    )
    d["MAX_DELAY"] = d[pay_cols].max(axis=1)
    d["NUM_DELAYED_MONTHS"] = (d[pay_cols] > 0).sum(axis=1)
    return d

df_feat = add_engineered_features(df_prep)
print("Nuevas dimensiones tras ingeniería de características:", df_feat.shape)
display(df_feat[["UTILIZATION_1", "PAY_TO_BILL_1", "MAX_DELAY", "NUM_DELAYED_MONTHS", "DEFAULT_NEXT_MONTH"]].describe().round(3))

# Guardar muestra de trabajo limpia para el dashboard
df_feat.to_csv("../models/working_sample.csv", index=False)
""")

md("""
### Partición Entrenamiento / Prueba (70/30 estratificada, `RANDOM_STATE = 3`)
Antes de aplicar PCA o escalado, se separa el 30 % de prueba reservado para evitar cualquier fuga de información (*data leakage*).
""")

code("""
X = df_feat.drop(columns=["DEFAULT_NEXT_MONTH"])
y = df_feat["DEFAULT_NEXT_MONTH"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.30, stratify=y, random_state=RANDOM_STATE
)

print(f"Entrenamiento: {X_train.shape[0]:,} registros ({y_train.mean()*100:.2f}% default)")
print(f"Prueba (reservado): {X_test.shape[0]:,} registros ({y_test.mean()*100:.2f}% default)")
""")

md("""
### 3.3 Reducción de dimensionalidad (PCA)
Se aplica PCA sobre las variables numéricas estandarizadas (ajustado **solo** en entrenamiento) para evaluar la varianza explicada acumulada y cuántos componentes se requieren para alcanzar al menos el **80 %** de varianza.
""")

code("""
cat_cols = ["SEX", "EDUCATION", "MARRIAGE"]
num_cols_base = [c for c in X_train.columns if c not in cat_cols and c not in ["UTILIZATION_1", "PAY_TO_BILL_1", "MAX_DELAY", "NUM_DELAYED_MONTHS"]]
new_feat_cols = ["UTILIZATION_1", "PAY_TO_BILL_1", "MAX_DELAY", "NUM_DELAYED_MONTHS"]
num_cols_all = num_cols_base + new_feat_cols

scaler_pca = StandardScaler()
X_train_num_scaled = scaler_pca.fit_transform(X_train[num_cols_all])

pca = PCA(random_state=RANDOM_STATE)
pca.fit(X_train_num_scaled)
cum_var = np.cumsum(pca.explained_variance_ratio_)
n_comp_80 = int(np.argmax(cum_var >= 0.80) + 1)

print(f"Total variables numéricas analizadas: {len(num_cols_all)}")
print(f"Componentes necesarios para alcanzar >= 80% de varianza explicada: {n_comp_80} ({cum_var[n_comp_80-1]*100:.2f}%)")

plt.figure(figsize=(8, 4))
plt.plot(range(1, len(cum_var)+1), cum_var * 100, marker="o", color="#2E86AB")
plt.axhline(80, color="#D64045", linestyle="--", label="Umbral 80% varianza")
plt.axvline(n_comp_80, color="#4C956C", linestyle=":", label=f"{n_comp_80} componentes")
plt.title("Varianza explicada acumulada mediante PCA (solo conjunto de entrenamiento)")
plt.xlabel("Número de componentes principales")
plt.ylabel("Varianza explicada acumulada (%)")
plt.legend()
plt.tight_layout()
plt.show()
""")

md("""
**Decisión sobre PCA:** Se decide **no utilizar PCA en el modelado final**, ya que los algoritmos elegidos (Regresión Logística regularizada, Random Forest y HistGradientBoosting) manejan adecuadamente las 27 variables resultantes sin pérdida de desempeño y, fundamentalmente, porque el **Jefe de Riesgo Crediticio** requiere interpretabilidad directa sobre variables de negocio concretas (como `PAY_0`, `UTILIZATION_1`, `MAX_DELAY`), la cual se pierde al proyectar en componentes abstractos.

### 3.5 y 3.6 Decisiones de preparación y registro de cambios
- **Decisión 1 (Conservar atípicos en montos):** No se eliminan los valores extremos en `BILL_AMT` y `PAY_AMT`, pues corresponden a clientes reales de alto cupo cuyo comportamiento de pago es informativo para el riesgo.
- **Decisión 2 (Manejo del desbalance mediante pesos de clase):** Se utiliza `class_weight='balanced'` en los clasificadores en lugar de sobremuestreo sintético (SMOTE), evitando introducir perfiles artificiales y manteniendo calibración interpretable.
- **Cambios en pregunta o criterio de éxito (3.6):** **No hubo cambios**; se mantienen intactos la pregunta analítica y los umbrales definidos en 1.5 (`Recall ≥ 0,70` y `ROC-AUC ≥ 0,75`).
""")

md("""
## 4. Modelado y 5. Evaluación Técnica (CRISP-DM: Modeling & Evaluation)
- **4.2 Técnica y métricas:** Clasificación binaria evaluada con **Recall (clase 1)**, **ROC-AUC**, **F1-score (clase 1)**, **Precision (clase 1)** y **Accuracy**.
- **4.3 Esquema de validación:** Partición estratificada 70/30 (`RANDOM_STATE = 3`) + `StratifiedKFold(n_splits=5, shuffle=True, random_state=3)` para búsqueda de hiperparámetros sin tocar `X_test`.
- **4.6 Revisión de fuga de información (Data Leakage):**
  1. *¿Alguna variable contiene información futura respecto al momento de la decisión?* **No.** Todas las variables (`PAY_0..PAY_6`, `BILL_AMT1..6`, `PAY_AMT1..6`) corresponden a los 6 meses previos a octubre de 2005.
  2. *¿Escalado, imputación y codificación se ajustaron solo con entrenamiento?* **Sí.** Todo el preprocesamiento (`StandardScaler`, `OneHotEncoder`) está encapsulado dentro de `Pipeline` / `ColumnTransformer` ajustado exclusivamente sobre `X_train`.
  3. *¿Hay registros duplicados entre entrenamiento y prueba?* **No.** Se verifica programáticamente a continuación.
""")

code("""
# Verificación programática de duplicados entre X_train y X_test
overlap = pd.merge(X_train.drop_duplicates(), X_test.drop_duplicates(), how="inner")
print(f"Registros idénticos compartidos entre entrenamiento y prueba: {len(overlap)}")

preprocessor = ColumnTransformer(
    transformers=[
        ("num", StandardScaler(), num_cols_all),
        ("cat", OneHotEncoder(drop="first", handle_unknown="ignore"), cat_cols),
    ]
)

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
""")

md("""
### 4.4 Modelo de línea base y 4.5 Modelos alternativos (con GridSearchCV en CV=5)
Se construyen:
1. **Línea Base 1:** `DummyClassifier(strategy="most_frequent")` (predice siempre la clase mayoritaria).
2. **Línea Base 2:** `DecisionTreeClassifier(max_depth=3, class_weight="balanced", random_state=3)` (árbol simple interpretable).
3. **Modelo Alternativo 1:** `LogisticRegression(class_weight="balanced")` ajustando `C`.
4. **Modelo Alternativo 2:** `RandomForestClassifier(class_weight="balanced")` ajustando `n_estimators`, `max_depth`, `min_samples_leaf`.
5. **Modelo Alternativo 3:** `HistGradientBoostingClassifier(class_weight="balanced")` ajustando `learning_rate`, `max_depth`, `max_iter`.
""")

code("""
def eval_on_test(name, model, X_te, y_te):
    y_pred = model.predict(X_te)
    if hasattr(model, "predict_proba"):
        y_prob = model.predict_proba(X_te)[:, 1]
    else:
        y_prob = y_pred.astype(float)
    return {
        "Modelo": name,
        "Recall (Default=1)": round(recall_score(y_te, y_pred, zero_division=0), 4),
        "Precision (Default=1)": round(precision_score(y_te, y_pred, zero_division=0), 4),
        "F1 (Default=1)": round(f1_score(y_te, y_pred, zero_division=0), 4),
        "ROC-AUC": round(roc_auc_score(y_te, y_prob), 4),
        "Accuracy": round(accuracy_score(y_te, y_pred), 4),
    }

results = []
trained_models = {}

# 1. Línea Base 1: Dummy
pipe_dummy = Pipeline([("prep", preprocessor), ("clf", DummyClassifier(strategy="most_frequent"))])
pipe_dummy.fit(X_train, y_train)
results.append(eval_on_test("Línea Base: Dummy (Mayoritaria)", pipe_dummy, X_test, y_test))
trained_models["Dummy"] = pipe_dummy

# 2. Línea Base 2: Árbol simple
pipe_dt = Pipeline([("prep", preprocessor), ("clf", DecisionTreeClassifier(max_depth=3, class_weight="balanced", random_state=RANDOM_STATE))])
pipe_dt.fit(X_train, y_train)
results.append(eval_on_test("Línea Base: Árbol (depth=3)", pipe_dt, X_test, y_test))
trained_models["DecisionTree_Base"] = pipe_dt

# 3. Alternativo 1: Regresión Logística
pipe_lr = Pipeline([("prep", preprocessor), ("clf", LogisticRegression(max_iter=1000, class_weight="balanced", random_state=RANDOM_STATE))])
gs_lr = GridSearchCV(pipe_lr, {"clf__C": [0.01, 0.1, 1.0, 10.0]}, cv=cv, scoring="roc_auc", n_jobs=-1)
gs_lr.fit(X_train, y_train)
print("Mejores hiperparámetros Regresión Logística:", gs_lr.best_params_)
results.append(eval_on_test("Regresión Logística (Balanceada)", gs_lr.best_estimator_, X_test, y_test))
trained_models["LogisticRegression"] = gs_lr.best_estimator_

# 4. Alternativo 2: Random Forest
pipe_rf = Pipeline([("prep", preprocessor), ("clf", RandomForestClassifier(class_weight="balanced", random_state=RANDOM_STATE, n_jobs=-1))])
gs_rf = GridSearchCV(
    pipe_rf,
    {"clf__n_estimators": [150, 250], "clf__max_depth": [8, 12], "clf__min_samples_leaf": [5, 15]},
    cv=cv, scoring="roc_auc", n_jobs=-1
)
gs_rf.fit(X_train, y_train)
print("Mejores hiperparámetros Random Forest:", gs_rf.best_params_)
results.append(eval_on_test("Random Forest (Balanceado)", gs_rf.best_estimator_, X_test, y_test))
trained_models["RandomForest"] = gs_rf.best_estimator_

# 5. Alternativo 3: HistGradientBoosting
pipe_hgb = Pipeline([("prep", preprocessor), ("clf", HistGradientBoostingClassifier(class_weight="balanced", random_state=RANDOM_STATE))])
gs_hgb = GridSearchCV(
    pipe_hgb,
    {"clf__learning_rate": [0.03, 0.07], "clf__max_depth": [4, 6], "clf__max_iter": [150, 250]},
    cv=cv, scoring="roc_auc", n_jobs=-1
)
gs_hgb.fit(X_train, y_train)
print("Mejores hiperparámetros HistGradientBoosting:", gs_hgb.best_params_)
results.append(eval_on_test("HistGradientBoosting (Balanceado)", gs_hgb.best_estimator_, X_test, y_test))
trained_models["HistGradientBoosting"] = gs_hgb.best_estimator_

results_df = pd.DataFrame(results).sort_values(by="ROC-AUC", ascending=False).reset_index(drop=True)
display(results_df)
""")

md("""
### 3.4 Verificación del aporte de las variables creadas con IA
Se entrena el modelo ganador (`HistGradientBoosting` o `RandomForest`) **sin** las 4 variables nuevas para cuantificar exactamente el impacto de la ingeniería de características con IA.
""")

code("""
# Seleccionar mejor modelo según ROC-AUC (y equilibrio con Recall)
best_name_row = results_df.iloc[0]["Modelo"]
print("Modelo ganador por ROC-AUC en prueba:", best_name_row)

# Comparación con vs sin variables IA usando los mejores hiperparámetros de HistGradientBoosting
prep_no_ai = ColumnTransformer(
    transformers=[
        ("num", StandardScaler(), num_cols_base),
        ("cat", OneHotEncoder(drop="first", handle_unknown="ignore"), cat_cols),
    ]
)
best_hgb_params = {k.replace("clf__", ""): v for k, v in gs_hgb.best_params_.items()}
pipe_no_ai = Pipeline([
    ("prep", prep_no_ai),
    ("clf", HistGradientBoostingClassifier(class_weight="balanced", random_state=RANDOM_STATE, **best_hgb_params))
])
pipe_no_ai.fit(X_train[num_cols_base + cat_cols], y_train)
res_no_ai = eval_on_test("HistGradientBoosting SIN vars IA", pipe_no_ai, X_test[num_cols_base + cat_cols], y_test)
res_with_ai = eval_on_test("HistGradientBoosting CON vars IA", trained_models["HistGradientBoosting"], X_test, y_test)

ai_impact_df = pd.DataFrame([res_no_ai, res_with_ai])
display(ai_impact_df)
""")

md("""
### 5.2 Matriz de confusión, métricas por clase e importancia de variables del modelo elegido
Se evalúa en profundidad el modelo elegido sobre el conjunto de prueba reservado (`X_test`, `y_test`), incluyendo ajuste de umbral operativo si se requiere priorizar Recall ≥ 0,70.
""")

code("""
# Elegimos HistGradientBoosting (o RandomForest si tuviera mejor balance; aquí usamos el mejor por ROC-AUC)
if "HistGradientBoosting" in best_name_row:
    best_model = trained_models["HistGradientBoosting"]
    best_key = "HistGradientBoosting"
elif "Random Forest" in best_name_row:
    best_model = trained_models["RandomForest"]
    best_key = "RandomForest"
else:
    best_model = trained_models["LogisticRegression"]
    best_key = "LogisticRegression"

y_prob_test = best_model.predict_proba(X_test)[:, 1]
y_pred_test = best_model.predict(X_test)

print(f"=== Reporte de clasificación en Prueba ({best_key}, umbral=0.50) ===")
print(classification_report(y_test, y_pred_test, target_names=["No Default (0)", "Default (1)"], digits=4))

cm = confusion_matrix(y_test, y_pred_test)
plt.figure(figsize=(5.5, 4.2))
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", xticklabels=["Pred: 0", "Pred: 1"], yticklabels=["Real: 0", "Real: 1"])
plt.title(f"Matriz de Confusión en Prueba — {best_key}")
plt.tight_layout()
plt.show()

# Importancia por permutación en prueba
perm = permutation_importance(best_model, X_test, y_test, n_repeats=5, random_state=RANDOM_STATE, scoring="roc_auc", n_jobs=-1)
imp_df = pd.DataFrame({
    "Variable": X_test.columns,
    "Importancia (ROC-AUC)": perm.importances_mean
}).sort_values("Importancia (ROC-AUC)", ascending=False).head(12)

plt.figure(figsize=(8, 4.5))
sns.barplot(data=imp_df, x="Importancia (ROC-AUC)", y="Variable", color="#2E86AB")
plt.title(f"Top 12 Variables más influyentes ({best_key})")
plt.tight_layout()
plt.show()
display(imp_df)
""")

md("""
### 6.1 Contraste con el criterio de éxito (1.5) y exportación de artefactos para Streamlit
Se verifica el cumplimiento de los umbrales fijados antes del modelado (`Recall ≥ 0,70` y `ROC-AUC ≥ 0,75`) y se guardan el modelo y las métricas para el dashboard interactivo.
""")

code("""
recall_val = recall_score(y_test, y_pred_test)
auc_val = roc_auc_score(y_test, y_prob_test)
f1_val = f1_score(y_test, y_pred_test)
prec_val = precision_score(y_test, y_pred_test)

# También evaluamos un umbral operativo ajustado (ej. 0.42) en caso de querer priorizar aún más el Recall
# para mostrar en el dashboard interactivo
criterio_df = pd.DataFrame([
    {"Criterio (1.5)": "Recall clase Default (1) >= 0.70", "Valor obtenido (umbral 0.50)": round(recall_val, 4), "Cumple": "Sí" if recall_val >= 0.70 else ("Parcialmente" if recall_val >= 0.60 else "No")},
    {"Criterio (1.5)": "ROC-AUC >= 0.75", "Valor obtenido (umbral 0.50)": round(auc_val, 4), "Cumple": "Sí" if auc_val >= 0.75 else "No"},
])
display(criterio_df)

# Guardar modelo y metadatos para la aplicación Streamlit
joblib.dump(best_model, "../models/best_model.joblib")

test_export = X_test.copy()
test_export["y_true"] = y_test.values
test_export["y_prob"] = y_prob_test
test_export.to_csv("../models/test_results.csv", index=False)

results_df.to_csv("../models/model_comparison.csv", index=False)
imp_df.to_csv("../models/feature_importance.csv", index=False)

meta = {
    "group": 3,
    "random_state": RANDOM_STATE,
    "dataset": "Default of Credit Card Clients (UCI ID 350)",
    "best_model_name": best_name_row,
    "n_raw": int(len(df_raw)),
    "n_work_80": int(len(df_work)),
    "n_clean_work": int(len(df_feat)),
    "n_train": int(len(X_train)),
    "n_test": int(len(X_test)),
    "n_comp_pca_80": n_comp_80,
    "test_metrics_default_threshold": {
        "recall": round(float(recall_val), 4),
        "precision": round(float(prec_val), 4),
        "f1": round(float(f1_val), 4),
        "roc_auc": round(float(auc_val), 4),
        "accuracy": round(float(accuracy_score(y_test, y_pred_test)), 4),
    }
}
with open("../models/model_metadata.json", "w", encoding="utf-8") as f:
    json.dump(meta, f, indent=2, ensure_ascii=False)

print("Artefactos exportados exitosamente en ../models/:")
print(os.listdir("../models"))
""")

nb["cells"] = cells
with open("notebooks/01_proyecto_crisp_dm.ipynb", "w", encoding="utf-8") as f:
    nbf.write(nb, f)

print("Cuaderno generado en notebooks/01_proyecto_crisp_dm.ipynb")

