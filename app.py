import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)

# -----------------------------------------------------------------------------
# Configuración de página y estilos CSS
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Riesgo Crediticio — Grupo 03 (Solemne III)",
    page_icon="💳",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }
    .hero-banner {
        background: linear-gradient(135deg, #102A43 0%, #1E4E79 100%);
        padding: 1.4rem 1.8rem;
        border-radius: 12px;
        color: #FFFFFF;
        margin-bottom: 1.2rem;
        box-shadow: 0 4px 12px rgba(16, 42, 67, 0.15);
    }
    .hero-banner h1 {
        margin: 0;
        font-size: 1.85rem;
        font-weight: 700;
        color: #FFFFFF;
    }
    .hero-banner p {
        margin: 0.45rem 0 0 0;
        font-size: 0.96rem;
        color: #D9E2EC;
    }
    div[data-testid="stMetric"] {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 0.75rem 1rem;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
    }
    .info-card {
        background-color: #F8FAFC;
        border-left: 4px solid #2E86AB;
        padding: 0.9rem 1.1rem;
        border-radius: 6px;
        margin-bottom: 0.8rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

BASE_DIR = Path(__file__).resolve().parent
MODELS_DIR = BASE_DIR / "models"

EDU_LABELS = {1: "Posgrado", 2: "Universidad", 3: "Secundaria", 4: "Otros"}
MAR_LABELS = {1: "Casado/a", 2: "Soltero/a", 3: "Otros"}
SEX_LABELS = {1: "Hombre", 2: "Mujer"}

REQUIRED_RAW_COLS = [
    "LIMIT_BAL", "SEX", "EDUCATION", "MARRIAGE", "AGE",
    "PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6",
    "BILL_AMT1", "BILL_AMT2", "BILL_AMT3", "BILL_AMT4", "BILL_AMT5", "BILL_AMT6",
    "PAY_AMT1", "PAY_AMT2", "PAY_AMT3", "PAY_AMT4", "PAY_AMT5", "PAY_AMT6",
]


@st.cache_resource
def load_model():
    return joblib.load(MODELS_DIR / "best_model.joblib")


@st.cache_data
def load_artifacts():
    with open(MODELS_DIR / "model_metadata.json", "r", encoding="utf-8") as f:
        meta = json.load(f)
    test_df = pd.read_csv(MODELS_DIR / "test_results.csv")
    comp_df = pd.read_csv(MODELS_DIR / "model_comparison.csv")
    imp_df = pd.read_csv(MODELS_DIR / "feature_importance.csv")
    return meta, test_df, comp_df, imp_df


def prepare_features(df_in: pd.DataFrame) -> pd.DataFrame:
    """Aplica la misma limpieza e ingeniería de características del cuaderno."""
    d = df_in.copy()
    d["EDUCATION"] = d["EDUCATION"].replace({0: 4, 5: 4, 6: 4})
    d["MARRIAGE"] = d["MARRIAGE"].replace({0: 3})
    pay_cols = ["PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6"]
    d["UTILIZATION_1"] = d["BILL_AMT1"] / np.maximum(d["LIMIT_BAL"], 1)
    d["PAY_TO_BILL_1"] = np.where(
        d["BILL_AMT1"] > 0,
        np.clip(d["PAY_AMT1"] / d["BILL_AMT1"], 0, 2),
        1.0,
    )
    d["MAX_DELAY"] = d[pay_cols].max(axis=1)
    d["NUM_DELAYED_MONTHS"] = (d[pay_cols] > 0).sum(axis=1)
    return d


# -----------------------------------------------------------------------------
# Carga de datos y modelo
# -----------------------------------------------------------------------------
try:
    model = load_model()
    meta, test_df, comp_df, imp_df = load_artifacts()
except Exception as exc:
    st.error(
        f"No se pudieron cargar los artefactos del modelo en `{MODELS_DIR}`. "
        f"Ejecute primero el cuaderno `notebooks/01_proyecto_crisp_dm.ipynb`. Detalle: {exc}"
    )
    st.stop()

# -----------------------------------------------------------------------------
# Barra lateral: Controles interactivos de exploración (Requisito 9.6)
# -----------------------------------------------------------------------------
st.sidebar.header("🎛️ Controles de Exploración")
st.sidebar.caption("Modifique estos parámetros para actualizar métricas, gráficos e indicadores.")

threshold = st.sidebar.slider(
    "1. Umbral de decisión (Prob. Default)",
    min_value=0.10,
    max_value=0.90,
    value=0.43,
    step=0.01,
    help="Umbral calibrado en CV out-of-fold: 0.43 (para Recall >= 0.70 en entrenamiento). Bajar el umbral prioriza detectar morosos.",
)

edu_options = ["Todos"] + [EDU_LABELS[k] for k in sorted(EDU_LABELS.keys())]
selected_edu = st.sidebar.selectbox(
    "2. Nivel Educativo",
    options=edu_options,
    index=0,
)

limit_min = int(test_df["LIMIT_BAL"].min())
limit_max = int(test_df["LIMIT_BAL"].max())
selected_limit = st.sidebar.slider(
    "3. Rango de Cupo Asignado (NT$)",
    min_value=limit_min,
    max_value=limit_max,
    value=(limit_min, limit_max),
    step=10000,
)

age_min = int(test_df["AGE"].min())
age_max = int(test_df["AGE"].max())
selected_age = st.sidebar.slider(
    "4. Rango de Edad (años)",
    min_value=age_min,
    max_value=age_max,
    value=(age_min, age_max),
    step=1,
)

st.sidebar.divider()
st.sidebar.markdown(
    f"**Grupo:** 0{meta['group']} (`RANDOM_STATE = {meta['random_state']}`)  \n"
    f"**Modelo ganador:** {meta['best_model_name']}  \n"
    f"**Muestra 80 %:** {meta['n_work_80']:,} registros  \n"
    f"**Prueba reservada (30 %):** {meta['n_test']:,} registros"
)

# Filtrar conjunto de prueba según controles
filtered_df = test_df[
    (test_df["LIMIT_BAL"] >= selected_limit[0])
    & (test_df["LIMIT_BAL"] <= selected_limit[1])
    & (test_df["AGE"] >= selected_age[0])
    & (test_df["AGE"] <= selected_age[1])
].copy()

if selected_edu != "Todos":
    inv_edu = {v: k for k, v in EDU_LABELS.items()}
    filtered_df = filtered_df[filtered_df["EDUCATION"] == inv_edu[selected_edu]]

# -----------------------------------------------------------------------------
# Encabezado ejecutivo y contexto
# -----------------------------------------------------------------------------
st.markdown(
    """
    <div class="hero-banner">
        <h1>💳 Sistema de Alerta Temprana de Mora en Tarjetas de Crédito</h1>
        <p>
            <strong>Usuario objetivo:</strong> Jefe de Riesgo Crediticio &nbsp;|&nbsp;
            <strong>Fuente:</strong> UCI Default of Credit Card Clients (ID 350, Taiwán 2005) &nbsp;|&nbsp;
            <strong>Metodología:</strong> CRISP-DM (Grupo 03, semilla = 3)
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

c_ctx1, c_ctx2 = st.columns(2)
with c_ctx1:
    st.markdown(
        """
        <div class="info-card">
            <strong>🎯 Contexto y Decisión de Negocio</strong><br>
            Anticipar qué clientes caerán en incumplimiento el próximo mes permite al
            <strong>Jefe de Riesgo Crediticio</strong> activar medidas preventivas tempranas
            (recordatorio prioritario, congelamiento preventivo de ampliación de cupo o plan de cuotas)
            antes del cierre del ciclo de facturación.
        </div>
        """,
        unsafe_allow_html=True,
    )
with c_ctx2:
    st.markdown(
        """
        <div class="info-card">
            <strong>💡 Hallazgo Principal e Implicación</strong><br>
            El estado de pago reciente (<code>PAY_0</code>) y las variables creadas con IA
            (<code>NUM_DELAYED_MONTHS</code>, <code>UTILIZATION_1</code> y <code>MAX_DELAY</code>) dominan la predicción.
            <strong>Random Forest (Balanceado)</strong> logra <strong>ROC-AUC = 0.7790</strong> en prueba;
            con umbral <code>0.50</code> obtiene <strong>Recall = 0.6162</strong> y con el umbral calibrado en CV (<code>0.43</code>) alcanza <strong>0.6715</strong>.
        </div>
        """,
        unsafe_allow_html=True,
    )

# -----------------------------------------------------------------------------
# Pestañas principales
# -----------------------------------------------------------------------------
tab_eval, tab_explore, tab_predict, tab_method = st.tabs([
    "📊 Resultados del Modelo",
    "🔍 Exploración de Cartera",
    "🧪 Evaluar Nuevo Cliente / CSV",
    "📋 Ficha CRISP-DM y Límites",
])

# === TAB 1: Resultados del Modelo (9.2) ===
with tab_eval:
    if len(filtered_df) == 0:
        st.warning("No hay registros en el segmento seleccionado. Amplíe los filtros en la barra lateral.")
    else:
        y_true = filtered_df["y_true"].values
        y_prob = filtered_df["y_prob"].values
        y_pred = (y_prob >= threshold).astype(int)

        rec = recall_score(y_true, y_pred, zero_division=0)
        prec = precision_score(y_true, y_pred, zero_division=0)
        f1 = f1_score(y_true, y_pred, zero_division=0)
        acc = accuracy_score(y_true, y_pred)
        auc = roc_auc_score(y_true, y_prob) if len(np.unique(y_true)) > 1 else np.nan

        cm = confusion_matrix(y_true, y_pred, labels=[0, 1])
        tn, fp, fn, tp = cm.ravel()
        alerted_pct = (y_pred.sum() / len(y_pred)) * 100
        real_default_pct = (y_true.mean()) * 100

        st.subheader(f"Desempeño Técnico en Prueba ({len(filtered_df):,} clientes | Umbral = {threshold:.2f})")
        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("Recall (Default = 1)", f"{rec:.4f}", delta=f"{rec - 0.70:+.4f} vs meta 0.70")
        m2.metric("ROC-AUC", f"{auc:.4f}" if not np.isnan(auc) else "N/A", delta=f"{auc - 0.75:+.4f} vs meta 0.75" if not np.isnan(auc) else None)
        m3.metric("Precision (Default = 1)", f"{prec:.4f}")
        m4.metric("F1-score (Default = 1)", f"{f1:.4f}")
        m5.metric("Accuracy", f"{acc:.4f}")

        st.subheader("Impacto Operativo para Gestión de Riesgo")
        o1, o2, o3, o4, o5 = st.columns(5)
        o1.metric("Clientes Alertados", f"{int(tp + fp):,}", delta=f"{alerted_pct:.1f}% del segmento", delta_color="off")
        o2.metric("Morosos Capturados (VP)", f"{int(tp):,}")
        o3.metric("Morosos Omitidos (FN)", f"{int(fn):,}")
        o4.metric("Falsas Alarmas (FP)", f"{int(fp):,}")
        o5.metric("Tasa de Mora Real", f"{real_default_pct:.2f}%")

        c_left, c_right = st.columns(2)
        with c_left:
            fig_cm = px.imshow(
                cm,
                text_auto=True,
                color_continuous_scale="Blues",
                x=["Predicho: No Default (0)", "Predicho: Default (1)"],
                y=["Real: No Default (0)", "Real: Default (1)"],
                labels={"x": "Predicción del modelo", "y": "Valor real", "color": "Clientes"},
                title=f"Matriz de Confusión Interactiva (Umbral = {threshold:.2f})",
            )
            fig_cm.update_layout(height=400, template="plotly_white")
            st.plotly_chart(fig_cm, use_container_width=True)
            st.caption(
                "Interpretación: Los falsos negativos (abajo a la izquierda) son clientes morosos no alertados. "
                "Reducir el umbral disminuye las pérdidas por mora no detectada a cambio de gestionar más alertas."
            )

        with c_right:
            # Curva de sensibilidad del umbral
            thresholds_grid = np.linspace(0.15, 0.85, 29)
            rec_curve, prec_curve, f1_curve = [], [], []
            for t in thresholds_grid:
                yp = (y_prob >= t).astype(int)
                rec_curve.append(recall_score(y_true, yp, zero_division=0))
                prec_curve.append(precision_score(y_true, yp, zero_division=0))
                f1_curve.append(f1_score(y_true, yp, zero_division=0))

            fig_thr = go.Figure()
            fig_thr.add_trace(go.Scatter(x=thresholds_grid, y=rec_curve, mode="lines+markers", name="Recall (Sensibilidad)", line=dict(color="#D64045", width=2.5)))
            fig_thr.add_trace(go.Scatter(x=thresholds_grid, y=prec_curve, mode="lines+markers", name="Precision", line=dict(color="#2E86AB", width=2.5)))
            fig_thr.add_trace(go.Scatter(x=thresholds_grid, y=f1_curve, mode="lines", name="F1-score", line=dict(color="#4C956C", width=2, dash="dot")))
            fig_thr.add_vline(x=threshold, line_dash="dash", line_color="black", annotation_text=f"Umbral actual ({threshold:.2f})")
            fig_thr.add_hline(y=0.70, line_dash="dot", line_color="#D64045", annotation_text="Meta Recall 0.70")
            fig_thr.update_layout(
                title="Trade-off de Métricas según Umbral de Decisión",
                xaxis_title="Umbral de probabilidad",
                yaxis_title="Valor de la métrica (0 a 1)",
                height=400,
                template="plotly_white",
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            )
            st.plotly_chart(fig_thr, use_container_width=True)
            st.caption(
                "Interpretación: Permite al Jefe de Riesgo elegir el punto de corte óptimo según su capacidad operativa de gestión preventiva."
            )

        c_b1, c_b2 = st.columns(2)
        with c_b1:
            fig_imp = px.bar(
                imp_df.sort_values("Importancia (ROC-AUC)", ascending=True),
                x="Importancia (ROC-AUC)",
                y="Variable",
                orientation="h",
                title="Top 12 Variables más Influyentes (Importancia por Permutación)",
                labels={"Importancia (ROC-AUC)": "Caída promedio en ROC-AUC", "Variable": "Atributo"},
                color="Importancia (ROC-AUC)",
                color_continuous_scale="Teal",
            )
            fig_imp.update_layout(height=420, showlegend=False, template="plotly_white")
            st.plotly_chart(fig_imp, use_container_width=True)

        with c_b2:
            comp_melt = comp_df.melt(
                id_vars="Modelo",
                value_vars=["ROC-AUC", "Recall (Default=1)", "F1 (Default=1)"],
                var_name="Métrica",
                value_name="Valor",
            )
            fig_comp = px.bar(
                comp_melt,
                x="Valor",
                y="Modelo",
                color="Métrica",
                barmode="group",
                orientation="h",
                title="Comparación de Modelos en Conjunto de Prueba (Umbral 0.50)",
                labels={"Valor": "Puntaje (0 a 1)", "Modelo": ""},
                color_discrete_sequence=["#1E4E79", "#D64045", "#4C956C"],
            )
            fig_comp.update_layout(height=420, template="plotly_white", legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
            st.plotly_chart(fig_comp, use_container_width=True)

        with st.expander("Ver tabla numérica completa de comparación de modelos"):
            st.dataframe(comp_df, use_container_width=True, hide_index=True)

# === TAB 2: Exploración de Cartera (9.6) ===
with tab_explore:
    if len(filtered_df) == 0:
        st.warning("No hay registros en el segmento seleccionado. Amplíe los filtros en la barra lateral.")
    else:
        st.subheader(f"Perfil Financiero del Segmento Filtrado ({len(filtered_df):,} clientes)")
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Cupo Promedio", f"NT$ {filtered_df['LIMIT_BAL'].mean():,.0f}")
        k2.metric("Deuda Último Mes (Prom.)", f"NT$ {filtered_df['BILL_AMT1'].mean():,.0f}")
        k3.metric("Utilización Promedio", f"{filtered_df['UTILIZATION_1'].mean()*100:.1f}%")
        k4.metric("Edad Promedio", f"{filtered_df['AGE'].mean():.1f} años")

        g1, g2 = st.columns(2)
        with g1:
            plot_df = filtered_df.copy()
            plot_df["Estado Real"] = plot_df["y_true"].map({0: "No Default (0)", 1: "Default (1)"})
            fig_hist = px.histogram(
                plot_df,
                x="y_prob",
                color="Estado Real",
                nbins=30,
                barmode="overlay",
                opacity=0.72,
                title="Distribución de Probabilidad Predicha de Default",
                labels={"y_prob": "Probabilidad predicha de mora (0 a 1)", "count": "Cantidad de clientes"},
                color_discrete_map={"No Default (0)": "#2E86AB", "Default (1)": "#D64045"},
            )
            fig_hist.add_vline(x=threshold, line_dash="dash", line_color="black", annotation_text=f"Umbral {threshold:.2f}")
            fig_hist.update_layout(height=400, template="plotly_white")
            st.plotly_chart(fig_hist, use_container_width=True)

        with g2:
            if len(np.unique(filtered_df["y_true"])) > 1:
                fpr, tpr, _ = roc_curve(filtered_df["y_true"], filtered_df["y_prob"])
                auc_seg = roc_auc_score(filtered_df["y_true"], filtered_df["y_prob"])
                fig_roc = go.Figure()
                fig_roc.add_trace(go.Scatter(x=fpr, y=tpr, mode="lines", name=f"Modelo (AUC={auc_seg:.3f})", line=dict(color="#1E4E79", width=2.8), fill="tozeroy", fillcolor="rgba(46, 134, 171, 0.12)"))
                fig_roc.add_trace(go.Scatter(x=[0, 1], y=[0, 1], mode="lines", name="Azar (AUC=0.50)", line=dict(color="gray", dash="dash")))
                fig_roc.update_layout(
                    title="Curva ROC del Segmento Filtrado",
                    xaxis_title="Tasa de Falsos Positivos (1 - Especificidad)",
                    yaxis_title="Tasa de Verdaderos Positivos (Recall)",
                    height=400,
                    template="plotly_white",
                )
                st.plotly_chart(fig_roc, use_container_width=True)
            else:
                st.info("Se necesitan ambas clases (0 y 1) en el segmento filtrado para trazar la curva ROC.")

        g3, g4 = st.columns(2)
        with g3:
            pay_summary = (
                filtered_df.groupby("PAY_0")
                .agg(clientes=("y_true", "count"), tasa_real=("y_true", "mean"), prob_media=("y_prob", "mean"))
                .reset_index()
            )
            pay_summary["Tasa Real (%)"] = (pay_summary["tasa_real"] * 100).round(2)
            pay_summary["Prob. Media Modelo (%)"] = (pay_summary["prob_media"] * 100).round(2)
            fig_pay = px.bar(
                pay_summary,
                x="PAY_0",
                y=["Tasa Real (%)", "Prob. Media Modelo (%)"],
                barmode="group",
                title="Mora Real vs. Predicha según Estado de Pago Reciente (PAY_0)",
                labels={"PAY_0": "PAY_0 (-2: sin uso, -1: total, 0: rotativo, ≥1: meses atraso)", "value": "Porcentaje (%)", "variable": "Serie"},
                color_discrete_sequence=["#D64045", "#2E86AB"],
            )
            fig_pay.update_layout(height=400, template="plotly_white")
            st.plotly_chart(fig_pay, use_container_width=True)

        with g4:
            # Heatmap: Tasa de mora real según MAX_DELAY y tramo de utilización
            hm_df = filtered_df.copy()
            hm_df["Tramo Utilización"] = pd.cut(
                hm_df["UTILIZATION_1"],
                bins=[-np.inf, 0.2, 0.5, 0.8, np.inf],
                labels=["< 20%", "20% - 50%", "50% - 80%", "> 80%"],
            )
            hm_df["Peor Atraso (MAX_DELAY)"] = hm_df["MAX_DELAY"].clip(-2, 4)
            pivot_hm = hm_df.pivot_table(
                index="Tramo Utilización",
                columns="Peor Atraso (MAX_DELAY)",
                values="y_true",
                aggfunc="mean",
                observed=False,
            ) * 100
            fig_hm = px.imshow(
                pivot_hm.round(1),
                text_auto=True,
                color_continuous_scale="YlOrRd",
                title="Mapa de Riesgo: Tasa de Mora (%) por Utilización de Cupo y Peor Atraso",
                labels={"x": "Peor atraso últimos 6 meses (MAX_DELAY)", "y": "Utilización del cupo", "color": "% Mora"},
            )
            fig_hm.update_layout(height=400, template="plotly_white")
            st.plotly_chart(fig_hm, use_container_width=True)

# === TAB 3: Nuevo Registro / CSV (9.3 y 9.4) ===
with tab_predict:
    st.subheader("Evaluación de Riesgo para Nuevos Clientes")
    st.write("Ingrese los datos de un cliente mediante el formulario o cargue un archivo CSV con múltiples registros.")

    mode = st.radio("Modo de ingreso", ["Formulario individual", "Carga masiva (CSV)"], horizontal=True)

    if mode == "Formulario individual":
        with st.form("single_client_form"):
            c1, c2, c3 = st.columns(3)
            with c1:
                limit_bal = st.number_input("Cupo asignado (`LIMIT_BAL`, NT$)", min_value=1000, max_value=2000000, value=120000, step=10000)
                age = st.number_input("Edad (`AGE`, años)", min_value=18, max_value=100, value=34, step=1)
                sex = st.selectbox("Sexo (`SEX`)", options=[1, 2], format_func=lambda x: f"{x} - {SEX_LABELS[x]}")
                education = st.selectbox("Educación (`EDUCATION`)", options=[1, 2, 3, 4], index=1, format_func=lambda x: f"{x} - {EDU_LABELS[x]}")
                marriage = st.selectbox("Estado civil (`MARRIAGE`)", options=[1, 2, 3], index=1, format_func=lambda x: f"{x} - {MAR_LABELS[x]}")
            with c2:
                pay_0 = st.number_input("Estado pago mes actual (`PAY_0`)", min_value=-2, max_value=8, value=0, step=1)
                pay_2 = st.number_input("Estado pago mes -2 (`PAY_2`)", min_value=-2, max_value=8, value=0, step=1)
                pay_3 = st.number_input("Estado pago mes -3 (`PAY_3`)", min_value=-2, max_value=8, value=0, step=1)
                pay_4 = st.number_input("Estado pago mes -4 (`PAY_4`)", min_value=-2, max_value=8, value=0, step=1)
                pay_5 = st.number_input("Estado pago mes -5 (`PAY_5`)", min_value=-2, max_value=8, value=0, step=1)
                pay_6 = st.number_input("Estado pago mes -6 (`PAY_6`)", min_value=-2, max_value=8, value=0, step=1)
            with c3:
                bill_1 = st.number_input("Deuda facturada mes actual (`BILL_AMT1`, NT$)", value=45000, step=5000)
                bill_2 = st.number_input("Deuda mes -2 (`BILL_AMT2`, NT$)", value=42000, step=5000)
                bill_3 = st.number_input("Deuda mes -3 (`BILL_AMT3`, NT$)", value=40000, step=5000)
                bill_4 = st.number_input("Deuda mes -4 (`BILL_AMT4`, NT$)", value=38000, step=5000)
                bill_5 = st.number_input("Deuda mes -5 (`BILL_AMT5`, NT$)", value=35000, step=5000)
                bill_6 = st.number_input("Deuda mes -6 (`BILL_AMT6`, NT$)", value=30000, step=5000)

            p1, p2, p3, p4, p5, p6 = st.columns(6)
            pay_amt1 = p1.number_input("Pago 1", min_value=0, value=2000, step=500)
            pay_amt2 = p2.number_input("Pago 2", min_value=0, value=2000, step=500)
            pay_amt3 = p3.number_input("Pago 3", min_value=0, value=2000, step=500)
            pay_amt4 = p4.number_input("Pago 4", min_value=0, value=2000, step=500)
            pay_amt5 = p5.number_input("Pago 5", min_value=0, value=2000, step=500)
            pay_amt6 = p6.number_input("Pago 6", min_value=0, value=2000, step=500)

            submitted = st.form_submit_button("Predecir Riesgo de Incumplimiento", type="primary")

        if submitted:
            errors = []
            if limit_bal <= 0:
                errors.append("El cupo asignado (`LIMIT_BAL`) debe ser mayor a 0.")
            if not (18 <= age <= 100):
                errors.append("La edad (`AGE`) debe estar entre 18 y 100 años.")
            if errors:
                for err in errors:
                    st.error(f"Dato inválido: {err} Corrija el campo e intente nuevamente.")
            else:
                new_row = pd.DataFrame([{
                    "LIMIT_BAL": limit_bal, "SEX": sex, "EDUCATION": education, "MARRIAGE": marriage, "AGE": age,
                    "PAY_0": pay_0, "PAY_2": pay_2, "PAY_3": pay_3, "PAY_4": pay_4, "PAY_5": pay_5, "PAY_6": pay_6,
                    "BILL_AMT1": bill_1, "BILL_AMT2": bill_2, "BILL_AMT3": bill_3,
                    "BILL_AMT4": bill_4, "BILL_AMT5": bill_5, "BILL_AMT6": bill_6,
                    "PAY_AMT1": pay_amt1, "PAY_AMT2": pay_amt2, "PAY_AMT3": pay_amt3,
                    "PAY_AMT4": pay_amt4, "PAY_AMT5": pay_amt5, "PAY_AMT6": pay_amt6,
                }])
                prepared = prepare_features(new_row)
                prob = float(model.predict_proba(prepared)[:, 1][0])
                pred_cls = int(prob >= threshold)

                col_g, col_r = st.columns([1.1, 1.3])
                with col_g:
                    fig_gauge = go.Figure(
                        go.Indicator(
                            mode="gauge+number+delta",
                            value=prob * 100,
                            number={"suffix": "%", "valueformat": ".1f"},
                            delta={"reference": threshold * 100, "suffix": "% vs umbral"},
                            title={"text": "Probabilidad de Default"},
                            gauge={
                                "axis": {"range": [0, 100]},
                                "bar": {"color": "#D64045" if pred_cls == 1 else "#2E86AB"},
                                "steps": [
                                    {"range": [0, 30], "color": "#E6F4EA"},
                                    {"range": [30, threshold * 100], "color": "#FEF7E0"},
                                    {"range": [threshold * 100, 100], "color": "#FCE8E6"},
                                ],
                                "threshold": {
                                    "line": {"color": "black", "width": 3},
                                    "thickness": 0.8,
                                    "value": threshold * 100,
                                },
                            },
                        )
                    )
                    fig_gauge.update_layout(height=280, margin=dict(t=50, b=10, l=20, r=20))
                    st.plotly_chart(fig_gauge, use_container_width=True)

                with col_r:
                    st.metric(
                        "Resultado de Clasificación",
                        "1 — Riesgo de Mora (ALERTA)" if pred_cls == 1 else "0 — Sin Mora Esperada",
                    )
                    if pred_cls == 1:
                        st.error(
                            "**Acción recomendada (Jefe de Riesgo):** Activar gestión preventiva temprana "
                            "(recordatorio prioritario de pago, congelamiento preventivo de cupo o plan de cuotas)."
                        )
                    else:
                        st.success(
                            "**Acción recomendada (Jefe de Riesgo):** Cliente bajo el umbral de alerta; mantener seguimiento estándar."
                        )
                    st.markdown("**Indicadores derivados del cliente:**")
                    st.dataframe(
                        prepared[["UTILIZATION_1", "PAY_TO_BILL_1", "MAX_DELAY", "NUM_DELAYED_MONTHS"]].round(3),
                        use_container_width=True,
                        hide_index=True,
                    )

    else:
        sample_csv = test_df[REQUIRED_RAW_COLS].head(5).to_csv(index=False).encode("utf-8")
        st.download_button(
            "Descargar CSV de ejemplo (5 registros)",
            data=sample_csv,
            file_name="ejemplo_clientes.csv",
            mime="text/csv",
        )
        uploaded_file = st.file_uploader("Suba un archivo CSV con las 23 columnas del cliente", type=["csv"])
        if uploaded_file is not None:
            try:
                df_up = pd.read_csv(uploaded_file)
            except Exception as exc:
                st.error(f"No se pudo leer el archivo CSV. Verifique que esté en UTF-8 y separado por comas. Error: {exc}")
                df_up = None

            if df_up is not None:
                if df_up.empty:
                    st.error("El archivo CSV está vacío. Agregue al menos un registro de cliente.")
                else:
                    missing_cols = [c for c in REQUIRED_RAW_COLS if c not in df_up.columns]
                    if missing_cols:
                        st.error(
                            f"Faltan columnas obligatorias en el CSV: {', '.join(missing_cols)}. "
                            "Descargue el CSV de ejemplo para verificar el formato exacto."
                        )
                    else:
                        subset = df_up[REQUIRED_RAW_COLS].copy()
                        for col in REQUIRED_RAW_COLS:
                            subset[col] = pd.to_numeric(subset[col], errors="coerce")
                        if subset.isna().any().any():
                            bad_cols = subset.columns[subset.isna().any()].tolist()
                            st.error(
                                f"Existen valores faltantes o no numéricos en las columnas: {', '.join(bad_cols)}. "
                                "Complete o corrija esos valores antes de volver a cargar el archivo."
                            )
                        elif (subset["LIMIT_BAL"] <= 0).any() or (subset["AGE"] < 18).any():
                            st.error("Se detectaron registros con `LIMIT_BAL <= 0` o `AGE < 18`. Corrija esos valores inválidos.")
                        else:
                            prep_up = prepare_features(subset)
                            probs = model.predict_proba(prep_up)[:, 1]
                            preds = (probs >= threshold).astype(int)
                            out_df = df_up.copy()
                            out_df["Probabilidad_Default"] = np.round(probs, 4)
                            out_df["Clase_Predicha"] = preds
                            out_df["Etiqueta"] = np.where(preds == 1, "Default (Alerta)", "No Default")

                            s1, s2, s3 = st.columns(3)
                            s1.metric("Registros evaluados", f"{len(out_df):,}")
                            s2.metric("Clientes en Alerta (Default=1)", f"{int(preds.sum()):,}")
                            s3.metric("Probabilidad promedio", f"{probs.mean()*100:.1f}%")

                            st.dataframe(
                                out_df[["LIMIT_BAL", "AGE", "PAY_0", "Probabilidad_Default", "Clase_Predicha", "Etiqueta"]],
                                use_container_width=True,
                            )
                            st.download_button(
                                "Descargar resultados con predicciones (CSV)",
                                data=out_df.to_csv(index=False).encode("utf-8"),
                                file_name="predicciones_riesgo_crediticio.csv",
                                mime="text/csv",
                            )

# === TAB 4: Ficha CRISP-DM y Límites ===
with tab_method:
    st.subheader("Resumen Metodológico CRISP-DM y Gobernanza del Modelo")
    f1, f2 = st.columns(2)
    with f1:
        st.markdown(
            f"""
            **1. Datos y Muestreo (Etapa 2)**
            - **Dataset:** Default of Credit Card Clients (UCI ID 350, `DOI: 10.24432/C55S3H`).
            - **Datos sintéticos:** No (clientes reales de banco emisor en Taiwán, 2005).
            - **Muestra de trabajo:** 80 % estratificado por `DEFAULT_NEXT_MONTH` con `RANDOM_STATE = {meta['random_state']}` (**{meta['n_work_80']:,}** registros).
            - **Limpieza:** Se eliminó `ID`, se removieron 15 duplicados exactos de perfil en la muestra (quedando **{meta['n_clean_work']:,}**) y se agruparon códigos no documentados en `EDUCATION` y `MARRIAGE`.
            """
        )
        st.markdown(
            f"""
            **2. Preparación y Validación (Etapas 3 y 4)**
            - **Partición:** 70 % entrenamiento (**{meta['n_train']:,}**) / 30 % prueba reservada (**{meta['n_test']:,}**), estratificada.
            - **PCA:** {meta['n_comp_pca_80']} componentes explican ≥ 80 % de la varianza; no se aplica en el modelo final para preservar interpretabilidad directa.
            - **Ingeniería con IA:** 4 atributos creados (`UTILIZATION_1`, `PAY_TO_BILL_1`, `MAX_DELAY`, `NUM_DELAYED_MONTHS`).
            - **Fuga de información:** Preprocesamiento (`StandardScaler` + `OneHotEncoder`) encapsulado en `Pipeline` ajustado solo en entrenamiento; 0 registros compartidos entre train y test.
            """
        )
    with f2:
        st.markdown(
            """
            **3. Limitaciones Conocidas del Proyecto**
            1. **Antigüedad y contexto geográfico:** Los datos corresponden a Taiwán en 2005 (moneda NT$); los patrones de consumo actuales pueden diferir.
            2. **Variables ausentes:** No se dispone de ingreso mensual declarado, deuda en otras instituciones ni situación laboral.
            3. **Validación previa a producción:** Antes de automatizar decisiones crediticias, se requiere un piloto con datos recientes de la cartera vigente y monitoreo de deriva (*data drift*).
            """
        )
        st.info(
            "**Nota de transparencia:** Este dashboard refleja exactamente las métricas y artefactos generados en el cuaderno "
            "`notebooks/01_proyecto_crisp_dm.ipynb`."
        )
