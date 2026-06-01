# ==============================================================
# procesamiento.py — Etapa 2: Transformaciones con PySpark
# ==============================================================
from __future__ import annotations

import logging
from typing import TYPE_CHECKING

try:
    from pyspark.sql import DataFrame
    from pyspark.sql import functions as F
    from pyspark.sql.window import Window
except ImportError as exc:  # pragma: no cover
    raise ImportError(
        "PySpark no encontrado. Instala con: pip install pyspark\n"
        "También asegúrate de tener Java 11+ instalado y JAVA_HOME configurado."
    ) from exc

if TYPE_CHECKING:
    from pyspark.sql import DataFrame

logger = logging.getLogger(__name__)


# ── Transformación principal ──────────────────────────────────
def transformar_ventas(df: DataFrame) -> DataFrame:
    """
    Aplica todas las transformaciones al DataFrame de ventas:
      - Calcula total_venta = cantidad * precio
      - Extrae año, mes y trimestre desde la fecha
      - Clasifica ventas por volumen

    Args:
        df: DataFrame limpio proveniente de la etapa de ingesta.

    Returns:
        DataFrame enriquecido con columnas calculadas.
    """
    logger.info("[PROCESAMIENTO] Aplicando transformaciones...")

    df_transformado = (
        df
        # ── Columna principal del examen ──────────────────────
        .withColumn(
            "total_venta",
            F.round(F.col("cantidad") * F.col("precio"), 2)
        )
        # ── Dimensiones temporales ────────────────────────────
        .withColumn("anio",       F.year("fecha"))
        .withColumn("mes",        F.month("fecha"))
        .withColumn("trimestre",  F.quarter("fecha"))
        .withColumn(
            "nombre_mes",
            F.date_format("fecha", "MMMM")
        )
        # ── Clasificación de venta por monto ──────────────────
        .withColumn(
            "segmento_venta",
            F.when(F.col("total_venta") >= 5000, "Premium")
             .when(F.col("total_venta") >= 1000, "Alto")
             .when(F.col("total_venta") >= 300,  "Medio")
             .otherwise("Bajo")
        )
        # ── Precio unitario formateado ─────────────────────────
        .withColumn(
            "precio_str",
            F.concat(F.lit("$"), F.format_number("precio", 2))
        )
    )

    logger.info("[PROCESAMIENTO] Transformaciones completadas.")
    return df_transformado


# ── Agregaciones para reportes ────────────────────────────────
def calcular_kpis(df: DataFrame) -> dict:
    """
    Calcula KPIs de negocio desde el DataFrame transformado.

    Returns:
        Diccionario con las métricas principales del negocio.
    """
    logger.info("[KPIs] Calculando métricas de negocio...")

    # Métricas generales
    resumen = df.agg(
        F.count("id_venta")        .alias("total_transacciones"),
        F.sum("total_venta")       .alias("ingresos_totales"),
        F.avg("total_venta")       .alias("ticket_promedio"),
        F.max("total_venta")       .alias("venta_maxima"),
        F.min("total_venta")       .alias("venta_minima"),
        F.sum("cantidad")          .alias("unidades_vendidas"),
    ).collect()[0]

    kpis = {
        "total_transacciones": int(resumen["total_transacciones"]),
        "ingresos_totales":    round(float(resumen["ingresos_totales"]), 2),
        "ticket_promedio":     round(float(resumen["ticket_promedio"]), 2),
        "venta_maxima":        round(float(resumen["venta_maxima"]), 2),
        "venta_minima":        round(float(resumen["venta_minima"]), 2),
        "unidades_vendidas":   int(resumen["unidades_vendidas"]),
    }

    return kpis


def ventas_por_categoria(df: DataFrame) -> DataFrame:
    """Agrupa ventas por categoría de producto."""
    return (
        df.groupBy("categoria")
          .agg(
              F.count("id_venta")  .alias("transacciones"),
              F.sum("total_venta") .alias("ingresos"),
              F.sum("cantidad")    .alias("unidades"),
              F.avg("precio")      .alias("precio_promedio"),
          )
          .withColumn("ingresos",        F.round("ingresos", 2))
          .withColumn("precio_promedio", F.round("precio_promedio", 2))
          .orderBy(F.desc("ingresos"))
    )


def ventas_por_mes(df: DataFrame) -> DataFrame:
    """Agrupa ventas por año y mes para análisis de tendencia."""
    return (
        df.groupBy("anio", "mes", "nombre_mes")
          .agg(
              F.count("id_venta")  .alias("transacciones"),
              F.sum("total_venta") .alias("ingresos_mes"),
              F.sum("cantidad")    .alias("unidades_mes"),
          )
          .withColumn("ingresos_mes", F.round("ingresos_mes", 2))
          .orderBy("anio", "mes")
    )


def ventas_por_region(df: DataFrame) -> DataFrame:
    """Agrupa ventas por región geográfica."""
    return (
        df.groupBy("region")
          .agg(
              F.count("id_venta")  .alias("transacciones"),
              F.sum("total_venta") .alias("ingresos"),
              F.sum("cantidad")    .alias("unidades"),
          )
          .withColumn("ingresos", F.round("ingresos", 2))
          .orderBy(F.desc("ingresos"))
    )


def top_productos(df: DataFrame, n: int = 10) -> DataFrame:
    """Devuelve los N productos con mayores ingresos."""
    return (
        df.groupBy("producto", "categoria")
          .agg(
              F.sum("total_venta") .alias("ingresos_totales"),
              F.sum("cantidad")    .alias("unidades_vendidas"),
              F.count("id_venta") .alias("numero_ventas"),
          )
          .withColumn("ingresos_totales", F.round("ingresos_totales", 2))
          .orderBy(F.desc("ingresos_totales"))
          .limit(n)
    )


def tendencia_trimestral(df: DataFrame) -> DataFrame:
    """Calcula ventas por trimestre con crecimiento respecto al anterior."""
    df_trim = (
        df.groupBy("anio", "trimestre")
          .agg(F.sum("total_venta").alias("ingresos_trimestre"))
          .withColumn("ingresos_trimestre", F.round("ingresos_trimestre", 2))
          .orderBy("anio", "trimestre")
    )

    # Calcular crecimiento trimestral con window function
    w = Window.orderBy("anio", "trimestre")
    df_trim = df_trim.withColumn(
        "ingresos_anterior",
        F.lag("ingresos_trimestre").over(w)
    ).withColumn(
        "crecimiento_pct",
        F.when(
            F.col("ingresos_anterior").isNotNull(),
            F.round(
                ((F.col("ingresos_trimestre") - F.col("ingresos_anterior"))
                 / F.col("ingresos_anterior")) * 100, 2
            )
        ).otherwise(F.lit(None))
    ).drop("ingresos_anterior")

    return df_trim
