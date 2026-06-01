# ==============================================================
# main.py -- Punto de entrada principal del pipeline
# ==============================================================
from __future__ import annotations

import io
import logging
import sys
import time
from datetime import datetime
from pathlib import Path

# Forzar UTF-8 en stdout para compatibilidad con Windows (cp1252)
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

from pyspark.sql import SparkSession

# Agregar la raíz del proyecto al path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pipeline.config import (
    SPARK_APP_NAME, SPARK_MASTER, SPARK_LOG_LEVEL,
    CSV_FILE, PARQUET_FILE, REPORT_FILE, LOGS_DIR, REPORTS_DIR, TOP_N_PRODUCTOS,
)
from pipeline.ingesta import cargar_csv, validar_datos
from pipeline.procesamiento import (
    transformar_ventas, calcular_kpis,
    ventas_por_categoria, ventas_por_mes,
    ventas_por_region, top_productos, tendencia_trimestral,
)
from pipeline.almacenamiento import (
    guardar_parquet, guardar_csv_reporte, guardar_kpis_json,
)

# ── Configuración de logging ──────────────────────────────────
log_file = Path(LOGS_DIR) / f"pipeline_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
    handlers=[
        logging.FileHandler(log_file, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger("pipeline.main")

SEPARADOR = "=" * 62


def crear_spark_session() -> SparkSession:
    """Inicializa y devuelve la sesión de Spark configurada."""
    spark = (
        SparkSession.builder
        .appName(SPARK_APP_NAME)
        .master(SPARK_MASTER)
        .config("spark.sql.shuffle.partitions", "4")
        .config("spark.driver.memory", "2g")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel(SPARK_LOG_LEVEL)
    return spark


def imprimir_kpis(kpis: dict) -> None:
    """Imprime los KPIs de negocio en consola de forma legible."""
    sep = "-" * 62
    print(f"\n{sep}")
    print("  KPIs DE NEGOCIO -- RESUMEN EJECUTIVO")
    print(sep)
    print(f"  {'Total transacciones':30s}: {kpis['total_transacciones']:>10,}")
    print(f"  {'Ingresos totales':30s}: ${kpis['ingresos_totales']:>10,.2f}")
    print(f"  {'Ticket promedio':30s}: ${kpis['ticket_promedio']:>10,.2f}")
    print(f"  {'Venta maxima':30s}: ${kpis['venta_maxima']:>10,.2f}")
    print(f"  {'Venta minima':30s}: ${kpis['venta_minima']:>10,.2f}")
    print(f"  {'Unidades vendidas':30s}: {kpis['unidades_vendidas']:>10,}")
    print(f"{sep}\n")


def main():
    inicio = time.time()

    SEP = "=" * 62
    print(f"\n{SEP}")
    print("  PIPELINE DE INGENIERIA DE DATOS -- E-COMMERCE")
    print(f"  Inicio: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(SEP)

    # ── ETAPA 1: Inicializar Spark ────────────────────────────
    print("\n[1/6] Iniciando sesion de Spark...")
    spark = crear_spark_session()
    logger.info(f"Spark iniciado — versión: {spark.version}")

    # ── ETAPA 2: Ingesta ──────────────────────────────────────
    print("\n[2/6] Ingesta de datos...")
    df_raw = cargar_csv(spark, CSV_FILE)
    df_valido, metricas_calidad = validar_datos(df_raw)

    print(f"  [OK] Registros cargados  : {metricas_calidad['total_original']:,}")
    print(f"  [OK] Registros validos   : {metricas_calidad['total_valido']:,}")
    print(f"  [!]  Rechazados          : {metricas_calidad['rechazados']:,}")
    print(f"  [%]  Calidad de datos    : {metricas_calidad['pct_calidad']}%")

    # ── ETAPA 3: Procesamiento ────────────────────────────────
    print("\n[3/6] Procesamiento y transformacion...")
    df_procesado = transformar_ventas(df_valido)

    # Mostrar resultado principal (requerimiento del examen)
    print("\n  📋 Muestra de datos procesados (primeras 10 filas):")
    df_procesado.select(
        "id_venta", "producto", "categoria",
        "cantidad", "precio", "total_venta",
        "fecha", "region", "segmento_venta"
    ).show(10, truncate=False)

    # ── ETAPA 4: Calcular KPIs y reportes ────────────────────
    print("\n[4/6] Calculando KPIs y reportes analiticos...")

    kpis            = calcular_kpis(df_procesado)
    df_categorias   = ventas_por_categoria(df_procesado)
    df_mensual      = ventas_por_mes(df_procesado)
    df_regional     = ventas_por_region(df_procesado)
    df_top_prod     = top_productos(df_procesado, TOP_N_PRODUCTOS)
    df_trimestral   = tendencia_trimestral(df_procesado)

    imprimir_kpis(kpis)

    print("  📂 Ventas por categoría:")
    df_categorias.show(truncate=False)

    print("  📂 Tendencia mensual:")
    df_mensual.show(12, truncate=False)

    print("  📂 Ventas por región:")
    df_regional.show(truncate=False)

    print(f"  📂 Top {TOP_N_PRODUCTOS} productos:")
    df_top_prod.show(truncate=False)

    print("  📂 Tendencia trimestral:")
    df_trimestral.show(truncate=False)

    # ── ETAPA 5: Almacenamiento ───────────────────────────────
    print("\n[5/6] Almacenando resultados...")

    guardar_parquet(df_procesado, PARQUET_FILE, particion=["anio", "mes"])
    guardar_parquet(df_categorias, str(Path(REPORTS_DIR) / "ventas_por_categoria"))
    guardar_parquet(df_mensual,    str(Path(REPORTS_DIR) / "ventas_mensuales"))
    guardar_parquet(df_regional,   str(Path(REPORTS_DIR) / "ventas_por_region"))
    guardar_parquet(df_top_prod,   str(Path(REPORTS_DIR) / "top_productos"))
    guardar_parquet(df_trimestral, str(Path(REPORTS_DIR) / "tendencia_trimestral"))
    guardar_kpis_json(kpis, str(Path(REPORTS_DIR) / "kpis.json"))
    guardar_csv_reporte(df_procesado, REPORT_FILE)

    print("  [OK] Parquet particionado guardado.")
    print("  [OK] Reportes de agregaciones guardados.")
    print("  [OK] KPIs exportados a JSON.")
    print("  [OK] Reporte CSV exportado.")

    # ── ETAPA 6: Cierre ───────────────────────────────────────
    print("\n[6/6] Finalizando pipeline...")
    spark.stop()

    duracion = round(time.time() - inicio, 2)
    print(f"\n{SEP}")
    print(f"  [OK] PIPELINE COMPLETADO EXITOSAMENTE")
    print(f"  Duracion total: {duracion}s")
    print(f"  Resultados en : ./data/processed/")
    print(f"  Reportes en   : ./reports/")
    print(f"  Logs en       : ./logs/")
    print(SEP)
    logger.info(f"Pipeline finalizado en {duracion}s.")


if __name__ == "__main__":
    main()
