# Solemne III — Sistema de Alerta Temprana de Mora en Tarjetas de Crédito

**Asignatura:** Introducción a la Ciencia de Datos (Universidad San Sebastián)  
**Grupo:** 03 (`RANDOM_STATE = 3`)  
**Dataset:** [Default of Credit Card Clients — UCI ID 350](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients) (`DOI: 10.24432/C55S3H`)  
**Aplicación web pública (Streamlit):** https://solemne3-riesgo-crediticio-mhrhzjmrvclaqveby3gacb.streamlit.app/

---

## Estructura del Proyecto

- `data/default_credit_card.csv`: Conjunto de datos original descargado desde UCI (30.000 registros).
- `notebooks/01_proyecto_crisp_dm.ipynb`: Cuaderno Jupyter ejecutado de principio a fin con todas las etapas CRISP-DM (EDA, muestra estratificada 80 % con semilla `3`, limpieza, PCA, ingeniería de características con IA, validación cruzada `k=5` out-of-fold, evaluación única en prueba y exportación de artefactos).
- `models/`: Artefactos generados por el cuaderno (`best_model.joblib`, `model_metadata.json`, `cv_comparison.csv`, `model_comparison.csv`, `feature_importance.csv`, `test_results.csv`, `working_sample.csv`).
- `app.py`: Aplicación web interactiva desarrollada en **Streamlit + Plotly**.
- `requirements.txt`: Dependencias con versiones exactas fijadas para ejecución local y despliegue en la nube.

---

## Ejecución Local

1. Clonar este repositorio y ubicarse en la carpeta descargada:
   ```bash
   git clone <URL_DEL_REPOSITORIO>
   cd <nombre-de-la-carpeta-del-repo>
   ```

2. Instalar las dependencias:
   ```bash
   pip install -r requirements.txt
   ```

3. *(Opcional)* Si desea re-ejecutar el cuaderno desde cero:
   ```bash
   python -m jupyter nbconvert --to notebook --execute --inplace notebooks/01_proyecto_crisp_dm.ipynb
   ```

4. Iniciar el dashboard interactivo en Streamlit:
   ```bash
   python -m streamlit run app.py
   ```
   Se abrirá automáticamente en `http://localhost:8501`.

---

## Despliegue en Streamlit Community Cloud (URL Pública)

1. Subir este repositorio a GitHub (incluyendo `app.py`, `requirements.txt`, `data/` y `models/`).
2. Ingresar a [share.streamlit.io](https://share.streamlit.io/) con su cuenta de GitHub.
3. Seleccionar el repositorio, rama `main` y archivo principal `app.py`.
4. Hacer clic en **Deploy** para obtener la URL pública sin credenciales.
