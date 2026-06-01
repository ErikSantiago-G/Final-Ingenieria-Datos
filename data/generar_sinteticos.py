# ==============================================================
# generar_sinteticos.py -- Generacion de datos sinteticos
#
# Genera ~1,000 registros de ventas realistas con:
#   - Estacionalidad (picos en Nov-Dic)
#   - Variabilidad de precios por categoria
#   - Distribucion geografica ponderada
#   - Correlacion cantidad-precio inversamente proporcional
# ==============================================================
from __future__ import annotations

import sys
import io
import random
import numpy as np
import pandas as pd
from pathlib import Path
from datetime import date, timedelta

# Forzar UTF-8 en stdout para compatibilidad con Windows (cp1252)
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# ── Semilla para reproducibilidad ─────────────────────────────
random.seed(42)
np.random.seed(42)

# ── Catálogos de datos ────────────────────────────────────────
PRODUCTOS = {
    "Electronica": [
        ("Laptop Pro 15", 2200, 3500),
        ("Laptop Slim",   1600, 2800),
        ("Laptop Gaming", 2500, 4000),
        ("Monitor 4K",    600,  1200),
        ("Monitor Curvo", 500,  900),
        ("Smartphone X",  900,  1400),
        ("Tablet 10",     300,  600),
        ("Smart TV 55",   600,  1100),
        ("PC Gamer",      2800, 4500),
        ("Tarjeta Grafica",600, 1200),
    ],
    "Accesorios": [
        ("Mouse Inalambrico", 35,  80),
        ("Teclado Mecanico",  90, 180),
        ("Teclado Bluetooth", 55, 120),
        ("Cable HDMI",        10,  25),
        ("Hub USB-C",         45,  90),
        ("Pad Mouse XL",      20,  45),
        ("Funda Laptop",      25,  60),
        ("Docking Station",   150, 250),
        ("Mouse Vertical",    55,  95),
        ("Cargador Rapido",   20,  50),
    ],
    "Audio": [
        ("Auriculares BT",  120, 300),
        ("AirPods Pro",     230, 350),
        ("Bocinas BT",       60, 150),
        ("Microfono USB",    90, 200),
        ("Headset Gaming",   70, 160),
        ("Interfaz Audio",  180, 320),
    ],
    "Gaming": [
        ("Control PS5",    60,  90),
        ("Consola Xbox",  450, 600),
        ("Juego FIFA 25",  50,  70),
        ("Mouse Gaming",   70, 130),
        ("Teclado RGB",    80, 160),
        ("Headset Gaming", 70, 160),
    ],
    "Almacenamiento": [
        ("SSD 1TB",       140, 220),
        ("Disco Duro 2TB", 90, 160),
        ("RAM 32GB",      130, 200),
    ],
    "Redes": [
        ("Router WiFi 6", 150, 300),
        ("Switch Red",    200, 450),
    ],
    "Oficina": [
        ("Impresora Laser",    350, 600),
        ("Silla Ergonomica",   350, 700),
        ("Escritorio Ajustable",500, 900),
    ],
    "Streaming": [
        ("Capturadora Video", 100, 200),
        ("Ring Light",         30,  80),
        ("Camara Web 4K",     150, 300),
    ],
    "Fotografia": [
        ("Camera DSLR",  1200, 2500),
        ("Tripie Camara",  60, 120),
    ],
    "Wearables": [
        ("Apple Watch", 350, 600),
        ("Smartband",    50, 120),
    ],
}

# Peso de ventas por región (Ciudad de México concentra más ventas)
REGIONES = {
    "CDMX":        0.35,
    "Guadalajara": 0.20,
    "Monterrey":   0.18,
    "Puebla":      0.12,
    "Tijuana":     0.08,
    "Merida":      0.04,
    "Leon":        0.03,
}

# Peso estacional por mes (Nov-Dic pico por Buen Fin y Navidad)
ESTACIONALIDAD = {
    1: 0.07, 2: 0.06, 3: 0.07,
    4: 0.07, 5: 0.07, 6: 0.08,
    7: 0.08, 8: 0.07, 9: 0.08,
    10: 0.08, 11: 0.13, 12: 0.14,
}

N_CLIENTES  = 150
N_REGISTROS = 1000


def _fecha_aleatoria(anio: int = 2024) -> date:
    """Genera una fecha aleatoria con distribución estacional."""
    mes = random.choices(
        list(ESTACIONALIDAD.keys()),
        weights=list(ESTACIONALIDAD.values())
    )[0]
    # Días válidos en el mes
    inicio = date(anio, mes, 1)
    if mes == 12:
        fin = date(anio, 12, 31)
    else:
        fin = date(anio, mes + 1, 1) - timedelta(days=1)
    return inicio + timedelta(days=random.randint(0, (fin - inicio).days))


def generar_ventas(n: int = N_REGISTROS) -> pd.DataFrame:
    """Genera n registros de ventas sintéticos."""
    registros = []
    regiones = list(REGIONES.keys())
    pesos_region = list(REGIONES.values())
    categorias = list(PRODUCTOS.keys())
    clientes = [f"C{str(i).zfill(3)}" for i in range(1, N_CLIENTES + 1)]

    for id_venta in range(1, n + 1):
        # Seleccionar categoría y producto
        categoria = random.choice(categorias)
        producto_data = random.choice(PRODUCTOS[categoria])
        nombre_prod, precio_min, precio_max = producto_data

        # Precio con ruido gaussiano dentro del rango
        precio = round(
            np.clip(
                np.random.normal(
                    loc=(precio_min + precio_max) / 2,
                    scale=(precio_max - precio_min) / 4,
                ),
                precio_min, precio_max,
            ),
            2,
        )

        # Cantidad inversamente proporcional al precio
        if precio > 1000:
            cantidad = random.randint(1, 3)
        elif precio > 300:
            cantidad = random.randint(1, 5)
        else:
            cantidad = random.randint(1, 12)

        registros.append({
            "id_venta":   id_venta,
            "producto":   nombre_prod,
            "categoria":  categoria,
            "cantidad":   cantidad,
            "precio":     precio,
            "fecha":      str(_fecha_aleatoria(2024)),
            "region":     random.choices(regiones, weights=pesos_region)[0],
            "cliente_id": random.choice(clientes),
        })

    return pd.DataFrame(registros)


def main():
    out_dir = Path(__file__).parent / "raw"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "ventas_sinteticas.csv"

    print(f"Generando {N_REGISTROS} registros sinteticos...")
    df = generar_ventas(N_REGISTROS)

    df.to_csv(out_file, index=False)

    # Estadisticas rapidas
    df["total_venta"] = df["cantidad"] * df["precio"]
    print(f"\n[OK] Archivo guardado: {out_file}")
    sep = "-" * 50
    print(f"\n{sep}")
    print(f"  Registros generados : {len(df):,}")
    print(f"  Ingresos totales    : ${df['total_venta'].sum():,.2f}")
    print(f"  Ticket promedio     : ${df['total_venta'].mean():,.2f}")
    print(f"  Categorias          : {df['categoria'].nunique()}")
    print(f"  Productos unicos    : {df['producto'].nunique()}")
    print(f"  Clientes unicos     : {df['cliente_id'].nunique()}")
    print(f"  Rango de fechas     : {df['fecha'].min()} a {df['fecha'].max()}")
    print(sep)
    print("\nDistribucion por categoria:")
    print(
        df.groupby("categoria")["total_venta"]
        .agg(["count", "sum"])
        .rename(columns={"count": "ventas", "sum": "ingresos"})
        .sort_values("ingresos", ascending=False)
        .to_string()
    )


if __name__ == "__main__":
    main()
