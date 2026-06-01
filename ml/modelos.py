# ==============================================================
# ml/modelos.py — Modelos de Machine Learning sobre ventas
#
# Modelos implementados:
#   1. Regresión Lineal   → predice total_venta
#   2. Random Forest      → clasifica segmento de venta
#   3. KMeans Clustering  → agrupa productos por comportamiento
# ==============================================================

import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.cluster import KMeans
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import (
    mean_absolute_error, r2_score,
    classification_report, confusion_matrix,
    silhouette_score,
)
import joblib
import warnings
warnings.filterwarnings("ignore")

# ── Rutas ──────────────────────────────────────────────────────
BASE_DIR    = Path(__file__).resolve().parent.parent
DATA_DIR    = BASE_DIR / "data" / "raw"
MODELS_DIR  = BASE_DIR / "ml" / "modelos_guardados"
MODELS_DIR.mkdir(parents=True, exist_ok=True)

SEGMENTOS = ["Bajo", "Medio", "Alto", "Premium"]


def cargar_datos(usar_sinteticos: bool = True) -> pd.DataFrame:
    """Carga el CSV (sintético si existe, manual si no)."""
    archivo_sintetico = DATA_DIR / "ventas_sinteticas.csv"
    archivo_manual    = DATA_DIR / "ventas.csv"

    if usar_sinteticos and archivo_sintetico.exists():
        df = pd.read_csv(archivo_sintetico)
        print(f"[DATOS] Usando datos sintéticos: {len(df):,} registros")
    else:
        df = pd.read_csv(archivo_manual)
        print(f"[DATOS] Usando datos manuales: {len(df):,} registros")

    # Calcular columnas derivadas
    df["total_venta"] = df["cantidad"] * df["precio"]
    df["fecha"]       = pd.to_datetime(df["fecha"])
    df["mes"]         = df["fecha"].dt.month
    df["trimestre"]   = df["fecha"].dt.quarter
    df["dia_semana"]  = df["fecha"].dt.dayofweek

    # Segmento (variable objetivo clasificación)
    df["segmento"] = pd.cut(
        df["total_venta"],
        bins=[0, 300, 1000, 5000, np.inf],
        labels=SEGMENTOS,
    )

    return df


def _preparar_features(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Codifica variables categóricas y devuelve encoders."""
    encoders = {}
    df_enc = df.copy()

    for col in ["categoria", "region"]:
        le = LabelEncoder()
        df_enc[col + "_enc"] = le.fit_transform(df_enc[col].astype(str))
        encoders[col] = le

    return df_enc, encoders


# ── Modelo 1: Regresión ────────────────────────────────────────
def modelo_regresion(df: pd.DataFrame) -> dict:
    """
    Regresión para predecir total_venta a partir de:
    cantidad, precio, mes, trimestre, categoria, region.
    """
    print("\n[REGRESIÓN] Entrenando Random Forest Regressor...")
    df_enc, encoders = _preparar_features(df)

    features = ["cantidad", "precio", "mes", "trimestre",
                "dia_semana", "categoria_enc", "region_enc"]
    target   = "total_venta"

    X = df_enc[features]
    y = df_enc[target]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)

    mae = mean_absolute_error(y_test, y_pred)
    r2  = r2_score(y_test, y_pred)

    print(f"  MAE : ${mae:,.2f}")
    print(f"  R²  : {r2:.4f}")

    importancias = pd.Series(
        model.feature_importances_, index=features
    ).sort_values(ascending=False)

    joblib.dump(model, MODELS_DIR / "regresion_rf.pkl")

    return {
        "modelo":        model,
        "mae":           mae,
        "r2":            r2,
        "y_test":        y_test.values,
        "y_pred":        y_pred,
        "importancias":  importancias,
        "features":      features,
    }


# ── Modelo 2: Clasificación ────────────────────────────────────
def modelo_clasificacion(df: pd.DataFrame) -> dict:
    """
    Clasifica cada venta en segmento: Bajo / Medio / Alto / Premium.
    """
    print("\n[CLASIFICACIÓN] Entrenando Random Forest Classifier...")
    df_enc, encoders = _preparar_features(df)

    features = ["cantidad", "precio", "mes", "trimestre",
                "dia_semana", "categoria_enc", "region_enc"]
    target   = "segmento"

    df_valid = df_enc.dropna(subset=[target])
    X = df_valid[features]
    y = df_valid[target]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = RandomForestClassifier(
        n_estimators=100, random_state=42, n_jobs=-1, class_weight="balanced"
    )
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)

    reporte = classification_report(y_test, y_pred, output_dict=True)
    cm      = confusion_matrix(y_test, y_pred, labels=SEGMENTOS)

    print(f"  Accuracy: {reporte['accuracy']:.4f}")
    joblib.dump(model, MODELS_DIR / "clasificacion_rf.pkl")

    return {
        "modelo":    model,
        "y_test":    y_test.values,
        "y_pred":    y_pred,
        "reporte":   reporte,
        "cm":        cm,
        "clases":    SEGMENTOS,
        "features":  features,
        "importancias": pd.Series(
            model.feature_importances_, index=features
        ).sort_values(ascending=False),
    }


# ── Modelo 3: Clustering ───────────────────────────────────────
def modelo_clustering(df: pd.DataFrame, n_clusters: int = 4) -> dict:
    """
    KMeans para agrupar productos según comportamiento de ventas.
    """
    print(f"\n[CLUSTERING] KMeans con {n_clusters} clusters...")

    df_prod = (
        df.groupby("producto")
        .agg(
            total_ingresos=("total_venta", "sum"),
            total_unidades=("cantidad", "sum"),
            num_ventas=("id_venta", "count"),
            precio_promedio=("precio", "mean"),
        )
        .reset_index()
    )

    features = ["total_ingresos", "total_unidades", "num_ventas", "precio_promedio"]
    X = df_prod[features].values

    scaler   = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    model = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    labels = model.fit_predict(X_scaled)

    silhouette = silhouette_score(X_scaled, labels)
    print(f"  Silhouette Score: {silhouette:.4f}")

    df_prod["cluster"] = labels
    df_prod["cluster_nombre"] = df_prod["cluster"].map({
        0: "Nicho Premium",
        1: "Alto Volumen",
        2: "Económico Masivo",
        3: "Especializado",
    })

    joblib.dump(model,  MODELS_DIR / "kmeans.pkl")
    joblib.dump(scaler, MODELS_DIR / "scaler_kmeans.pkl")

    return {
        "modelo":      model,
        "df_productos": df_prod,
        "silhouette":  silhouette,
        "n_clusters":  n_clusters,
        "features":    features,
    }


def ejecutar_todos(df: pd.DataFrame) -> dict:
    """Entrena los 3 modelos y devuelve todos los resultados."""
    print("=" * 55)
    print("  ENTRENANDO MODELOS DE MACHINE LEARNING")
    print("=" * 55)
    return {
        "regresion":      modelo_regresion(df),
        "clasificacion":  modelo_clasificacion(df),
        "clustering":     modelo_clustering(df),
    }


if __name__ == "__main__":
    df = cargar_datos()
    resultados = ejecutar_todos(df)
    print("\n[OK] Todos los modelos entrenados y guardados en ml/modelos_guardados/")
