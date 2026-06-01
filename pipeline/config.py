# ==============================================================
# config.py — Configuración central del pipeline
# ==============================================================

import os
from pathlib import Path

# ── Rutas del proyecto ─────────────────────────────────────────
BASE_DIR     = Path(__file__).resolve().parent.parent
DATA_DIR     = BASE_DIR / "data"
RAW_DIR      = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
REPORTS_DIR  = BASE_DIR / "reports"
LOGS_DIR     = BASE_DIR / "logs"

# Crear directorios si no existen
for d in [PROCESSED_DIR, REPORTS_DIR, LOGS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ── Archivo de entrada ─────────────────────────────────────────
CSV_FILE     = str(RAW_DIR / "ventas.csv")
PARQUET_FILE = str(PROCESSED_DIR / "ventas_procesadas")
REPORT_FILE  = str(REPORTS_DIR / "reporte_ventas.csv")

# ── Configuración de Spark ────────────────────────────────────
SPARK_APP_NAME  = "Pipeline-Ventas-Ecommerce"
SPARK_MASTER    = os.getenv("SPARK_MASTER", "local[*]")
SPARK_LOG_LEVEL = "WARN"

# ── Esquema esperado del CSV ──────────────────────────────────
SCHEMA_FIELDS = [
    "id_venta",
    "producto",
    "categoria",
    "cantidad",
    "precio",
    "fecha",
    "region",
    "cliente_id",
]

# ── Parámetros de negocio ─────────────────────────────────────
TOP_N_PRODUCTOS = 10   # Top productos en el reporte
