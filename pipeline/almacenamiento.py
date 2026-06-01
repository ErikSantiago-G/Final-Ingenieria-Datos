# ==============================================================
# almacenamiento.py — Etapa 3: Persistencia de datos
# ==============================================================
from __future__ import annotations

import logging
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    # Solo se evalúa en herramientas de tipado (mypy, IDE);
    # no se ejecuta en runtime, evitando errores si PySpark
    # no está instalado o Java no está configurado.
    from pyspark.sql import DataFrame

logger = logging.getLogger(__name__)


def guardar_parquet(df: DataFrame, ruta: str, particion: list[str] | None = None) -> None:
    """
    Guarda el DataFrame en formato Parquet.

    Args:
        df:        DataFrame a guardar.
        ruta:      Directorio de destino.
        particion: Columnas para particionar los datos (opcional).
                   Ejemplo: ["anio", "mes"] para partición temporal.
    """
    writer = df.write.mode("overwrite")

    if particion:
        writer = writer.partitionBy(*particion)
        logger.info(f"[ALMACENAMIENTO] Particionando por: {particion}")

    writer.parquet(ruta)
    logger.info(f"[ALMACENAMIENTO] Parquet guardado en: {ruta}")


def guardar_csv_reporte(df: DataFrame, ruta: str) -> None:
    """
    Guarda un DataFrame como CSV en una sola partición (para reportes pequeños).

    Args:
        df:    DataFrame a exportar.
        ruta:  Ruta completa del archivo CSV de salida.
    """
    # Spark escribe en directorio; consolidamos en un solo archivo
    ruta_tmp = ruta + "_tmp"

    df.coalesce(1).write.mode("overwrite").option("header", "true").csv(ruta_tmp)

    # Mover el part-00000... al nombre de archivo final
    tmp_path = Path(ruta_tmp)
    out_path = Path(ruta)

    for part_file in tmp_path.glob("part-*.csv"):
        import shutil
        shutil.copy(str(part_file), str(out_path))
        break

    # Limpiar directorio temporal
    import shutil
    shutil.rmtree(str(tmp_path), ignore_errors=True)

    logger.info(f"[ALMACENAMIENTO] Reporte CSV guardado en: {ruta}")


def guardar_kpis_json(kpis: dict, ruta: str) -> None:
    """
    Persiste el diccionario de KPIs como archivo JSON.

    Args:
        kpis: Diccionario con métricas de negocio.
        ruta: Ruta del archivo JSON de salida.
    """
    import json
    from datetime import datetime

    output = {
        "generado_en": datetime.now().isoformat(),
        "kpis": kpis,
    }

    Path(ruta).parent.mkdir(parents=True, exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    logger.info(f"[ALMACENAMIENTO] KPIs guardados en: {ruta}")


def leer_parquet(spark, ruta: str) -> DataFrame:
    """
    Lee un directorio Parquet y devuelve el DataFrame.

    Args:
        spark: Sesión activa de Spark.
        ruta:  Directorio Parquet.

    Returns:
        DataFrame cargado desde Parquet.
    """
    df = spark.read.parquet(ruta)
    logger.info(f"[ALMACENAMIENTO] Parquet leído: {df.count():,} registros desde {ruta}")
    return df
