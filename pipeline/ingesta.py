# ==============================================================
# ingesta.py — Etapa 1: Carga de datos desde CSV
# ==============================================================
from __future__ import annotations

import logging
from typing import TYPE_CHECKING

try:
    from pyspark.sql import SparkSession, DataFrame
    from pyspark.sql.types import (
        StructType, StructField, IntegerType,
        StringType, DoubleType, DateType,
    )
except ImportError as exc:  # pragma: no cover
    raise ImportError(
        "PySpark no encontrado. Instala con: pip install pyspark\n"
        "También asegúrate de tener Java 11+ instalado y JAVA_HOME configurado."
    ) from exc

if TYPE_CHECKING:
    from pyspark.sql import DataFrame

logger = logging.getLogger(__name__)


# ── Esquema explícito del CSV de ventas ───────────────────────
VENTAS_SCHEMA = StructType([
    StructField("id_venta",   IntegerType(), nullable=False),
    StructField("producto",   StringType(),  nullable=False),
    StructField("categoria",  StringType(),  nullable=True),
    StructField("cantidad",   IntegerType(), nullable=False),
    StructField("precio",     DoubleType(),  nullable=False),
    StructField("fecha",      DateType(),    nullable=True),
    StructField("region",     StringType(),  nullable=True),
    StructField("cliente_id", StringType(),  nullable=True),
])


def cargar_csv(spark: SparkSession, ruta_csv: str) -> DataFrame:
    """
    Carga el archivo CSV de ventas y aplica el esquema definido.

    Args:
        spark:     Sesión activa de Spark.
        ruta_csv:  Ruta al archivo CSV de ventas.

    Returns:
        DataFrame con los datos cargados y el esquema tipado.
    """
    logger.info(f"[INGESTA] Cargando archivo: {ruta_csv}")

    df = (
        spark.read
        .option("header", "true")
        .option("dateFormat", "yyyy-MM-dd")
        .option("mode", "DROPMALFORMED")   # Descarta filas con errores de formato
        .schema(VENTAS_SCHEMA)
        .csv(ruta_csv)
    )

    total = df.count()
    logger.info(f"[INGESTA] Registros cargados: {total:,}")

    return df


def validar_datos(df: DataFrame) -> tuple[DataFrame, dict]:
    """
    Aplica validaciones básicas de calidad de datos.

    Returns:
        Tuple (DataFrame limpio, dict con métricas de calidad)
    """
    total_original = df.count()

    # Eliminar filas con campos críticos nulos
    df_valido = df.dropna(subset=["id_venta", "producto", "cantidad", "precio"])

    # Eliminar registros con precio o cantidad <= 0
    df_valido = df_valido.filter(
        (df_valido["precio"] > 0) & (df_valido["cantidad"] > 0)
    )

    total_valido = df_valido.count()
    rechazados   = total_original - total_valido

    metricas = {
        "total_original": total_original,
        "total_valido":   total_valido,
        "rechazados":     rechazados,
        "pct_calidad":    round((total_valido / total_original) * 100, 2) if total_original > 0 else 0,
    }

    logger.info(f"[VALIDACION] Total original : {total_original:,}")
    logger.info(f"[VALIDACION] Registros válidos: {total_valido:,}")
    logger.info(f"[VALIDACION] Rechazados       : {rechazados:,}")
    logger.info(f"[VALIDACION] Calidad de datos : {metricas['pct_calidad']}%")

    return df_valido, metricas
