# ==============================================================
# ml/visualizaciones.py -- Graficas con Matplotlib / Seaborn
# ==============================================================
from __future__ import annotations

import sys
import io
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
from pathlib import Path
import warnings
warnings.filterwarnings("ignore")

# Forzar UTF-8 en stdout para compatibilidad con Windows (cp1252)
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# ── Estilo global ──────────────────────────────────────────────
plt.rcParams.update({
    "figure.facecolor":  "#0e1117",
    "axes.facecolor":    "#1a1d27",
    "axes.edgecolor":    "#2d3245",
    "axes.labelcolor":   "#c9d1e0",
    "axes.titlecolor":   "#ffffff",
    "xtick.color":       "#8b92a5",
    "ytick.color":       "#8b92a5",
    "text.color":        "#c9d1e0",
    "grid.color":        "#2d3245",
    "grid.linestyle":    "--",
    "grid.alpha":        0.6,
    "font.family":       "DejaVu Sans",
    "font.size":         11,
    "axes.titlesize":    14,
    "axes.titleweight":  "bold",
    "axes.titlepad":     16,
})

PALETTE    = ["#6c63ff", "#ff6584", "#43e97b", "#f7971e",
              "#4facfe", "#fa709a", "#a18cd1", "#ffecd2"]
GRADIENTE  = ["#6c63ff", "#a855f7", "#ec4899", "#f97316", "#facc15"]

OUT_DIR = Path(__file__).resolve().parent.parent / "reports" / "graficas"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def _guardar(fig: plt.Figure, nombre: str) -> str:
    ruta = OUT_DIR / nombre
    fig.savefig(ruta, dpi=150, bbox_inches="tight",
                facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"  [OK] {nombre}")
    return str(ruta)


# ── 1. Barras: ingresos por categoría ─────────────────────────
def grafica_barras_categoria(df: pd.DataFrame) -> str:
    agg = (
        df.groupby("categoria")["total_venta"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )

    fig, ax = plt.subplots(figsize=(12, 6))
    bars = ax.bar(
        agg["categoria"], agg["total_venta"],
        color=PALETTE[:len(agg)],
        edgecolor="none", width=0.65
    )
    # Etiquetas sobre barras
    for bar, val in zip(bars, agg["total_venta"]):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + agg["total_venta"].max() * 0.01,
            f"${val:,.0f}",
            ha="center", va="bottom", fontsize=9, color="#ffffff"
        )

    ax.set_title("💰 Ingresos Totales por Categoría")
    ax.set_xlabel("Categoría")
    ax.set_ylabel("Ingresos (MXN $)")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x/1000:.0f}K"))
    ax.tick_params(axis="x", rotation=30)
    ax.grid(axis="y")
    fig.tight_layout()
    return _guardar(fig, "barras_categoria.png")


# ── 2. Heatmap: ventas por mes y categoría ────────────────────
def grafica_heatmap_mes_categoria(df: pd.DataFrame) -> str:
    pivot = (
        df.groupby(["mes", "categoria"])["total_venta"]
        .sum()
        .unstack(fill_value=0)
        .div(1000)  # en miles
    )

    fig, ax = plt.subplots(figsize=(14, 7))
    sns.heatmap(
        pivot,
        ax=ax,
        cmap="RdYlGn",
        linewidths=0.5,
        linecolor="#0e1117",
        annot=True,
        fmt=".0f",
        annot_kws={"size": 8},
        cbar_kws={"label": "Ingresos (miles $)"},
    )
    meses = ["Ene", "Feb", "Mar", "Abr", "May", "Jun",
             "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
    ax.set_yticklabels(meses[:len(pivot)], rotation=0)
    ax.set_title("🗓️ Heatmap: Ingresos por Mes y Categoría (miles $)")
    ax.set_xlabel("Categoría")
    ax.set_ylabel("Mes")
    ax.tick_params(axis="x", rotation=35)
    fig.tight_layout()
    return _guardar(fig, "heatmap_mes_categoria.png")


# ── 3. Heatmap: correlación de variables numéricas ────────────
def grafica_heatmap_correlacion(df: pd.DataFrame) -> str:
    num_cols = ["cantidad", "precio", "total_venta", "mes", "trimestre"]
    corr = df[num_cols].corr()

    fig, ax = plt.subplots(figsize=(8, 6))
    mask = np.triu(np.ones_like(corr, dtype=bool), k=1)
    sns.heatmap(
        corr,
        ax=ax,
        mask=mask,
        cmap="coolwarm",
        center=0,
        vmin=-1, vmax=1,
        annot=True,
        fmt=".2f",
        square=True,
        linewidths=0.8,
        linecolor="#0e1117",
        cbar_kws={"shrink": 0.85},
    )
    ax.set_title("🔗 Correlación entre Variables Numéricas")
    fig.tight_layout()
    return _guardar(fig, "heatmap_correlacion.png")


# ── 4. Línea: tendencia mensual de ingresos ───────────────────
def grafica_tendencia_mensual(df: pd.DataFrame) -> str:
    monthly = (
        df.groupby("mes")["total_venta"]
        .sum()
        .reset_index()
        .sort_values("mes")
    )

    fig, ax = plt.subplots(figsize=(12, 5))
    x = monthly["mes"]
    y = monthly["total_venta"]

    ax.fill_between(x, y, alpha=0.25, color="#6c63ff")
    ax.plot(x, y, color="#6c63ff", linewidth=2.5, marker="o",
            markersize=8, markerfacecolor="#fff", markeredgecolor="#6c63ff",
            markeredgewidth=2)

    for xi, yi in zip(x, y):
        ax.annotate(
            f"${yi/1000:.1f}K",
            (xi, yi),
            textcoords="offset points",
            xytext=(0, 10),
            ha="center", fontsize=9, color="#c9d1e0"
        )

    meses_nombre = ["Ene", "Feb", "Mar", "Abr", "May", "Jun",
                    "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
    ax.set_xticks(range(1, 13))
    ax.set_xticklabels(meses_nombre)
    ax.set_title("📈 Tendencia de Ingresos Mensuales — 2024")
    ax.set_xlabel("Mes")
    ax.set_ylabel("Ingresos (MXN $)")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x/1000:.0f}K"))
    ax.grid(axis="y")
    fig.tight_layout()
    return _guardar(fig, "tendencia_mensual.png")


# ── 5. Scatter: cantidad vs total_venta por categoría ─────────
def grafica_scatter(df: pd.DataFrame) -> str:
    categorias = df["categoria"].unique()
    color_map  = {c: PALETTE[i % len(PALETTE)] for i, c in enumerate(categorias)}

    fig, ax = plt.subplots(figsize=(11, 7))
    for cat in categorias:
        subset = df[df["categoria"] == cat]
        ax.scatter(
            subset["cantidad"], subset["total_venta"],
            c=color_map[cat], label=cat,
            alpha=0.65, s=60, edgecolors="none"
        )

    ax.set_title("🔵 Cantidad Vendida vs Total Venta por Categoría")
    ax.set_xlabel("Cantidad")
    ax.set_ylabel("Total Venta (MXN $)")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    ax.legend(
        loc="upper right", framealpha=0.3, labelcolor="#c9d1e0",
        fontsize=9, fancybox=True
    )
    ax.grid(True)
    fig.tight_layout()
    return _guardar(fig, "scatter_cantidad_venta.png")


# ── 6. Barras horizontales: top 10 productos ──────────────────
def grafica_top_productos(df: pd.DataFrame, n: int = 10) -> str:
    top = (
        df.groupby("producto")["total_venta"]
        .sum()
        .nlargest(n)
        .sort_values()
    )

    fig, ax = plt.subplots(figsize=(11, 7))
    colors = [GRADIENTE[i % len(GRADIENTE)] for i in range(len(top))]
    bars = ax.barh(top.index, top.values, color=colors, edgecolor="none", height=0.65)

    for bar, val in zip(bars, top.values):
        ax.text(
            val + top.max() * 0.01,
            bar.get_y() + bar.get_height() / 2,
            f"${val:,.0f}",
            va="center", fontsize=9, color="#ffffff"
        )

    ax.set_title(f"🏆 Top {n} Productos por Ingresos")
    ax.set_xlabel("Ingresos Totales (MXN $)")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x/1000:.0f}K"))
    ax.grid(axis="x")
    fig.tight_layout()
    return _guardar(fig, "top_productos.png")


# ── 7. Barras agrupadas: ventas por región ────────────────────
def grafica_region(df: pd.DataFrame) -> str:
    agg = (
        df.groupby("region")
        .agg(ingresos=("total_venta", "sum"), transacciones=("id_venta", "count"))
        .sort_values("ingresos", ascending=False)
    )

    x     = np.arange(len(agg))
    width = 0.38

    fig, ax1 = plt.subplots(figsize=(12, 6))
    ax2 = ax1.twinx()

    ax1.bar(x - width / 2, agg["ingresos"],   width, color="#6c63ff", label="Ingresos $",      alpha=0.85)
    ax2.bar(x + width / 2, agg["transacciones"], width, color="#43e97b", label="Transacciones", alpha=0.85)

    ax1.set_xticks(x)
    ax1.set_xticklabels(agg.index, rotation=20)
    ax1.set_ylabel("Ingresos (MXN $)", color="#6c63ff")
    ax2.set_ylabel("Transacciones", color="#43e97b")
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x/1000:.0f}K"))
    ax1.tick_params(axis="y", labelcolor="#6c63ff")
    ax2.tick_params(axis="y", labelcolor="#43e97b")
    ax1.set_title("🗺️ Ventas e Ingresos por Región")

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper right",
               framealpha=0.3, labelcolor="#c9d1e0")
    ax1.grid(axis="y")
    fig.tight_layout()
    return _guardar(fig, "ventas_region.png")


# ── 8. Matriz de confusión ────────────────────────────────────
def grafica_confusion_matrix(cm: np.ndarray, clases: list) -> str:
    fig, ax = plt.subplots(figsize=(7, 6))
    sns.heatmap(
        cm, ax=ax,
        annot=True, fmt="d",
        cmap="Blues",
        xticklabels=clases,
        yticklabels=clases,
        linewidths=0.5,
        linecolor="#0e1117",
        cbar_kws={"shrink": 0.8},
    )
    ax.set_title("🎯 Matriz de Confusión — Clasificador de Segmento")
    ax.set_xlabel("Predicho")
    ax.set_ylabel("Real")
    fig.tight_layout()
    return _guardar(fig, "matriz_confusion.png")


# ── 9. Importancia de variables ────────────────────────────────
def grafica_feature_importance(importancias: pd.Series, titulo: str, nombre_archivo: str) -> str:
    fig, ax = plt.subplots(figsize=(9, 5))
    colors = [GRADIENTE[i % len(GRADIENTE)] for i in range(len(importancias))]
    importancias.plot(kind="barh", ax=ax, color=colors[::-1], edgecolor="none")
    ax.set_title(f"📊 {titulo}")
    ax.set_xlabel("Importancia")
    ax.invert_yaxis()
    ax.grid(axis="x")
    fig.tight_layout()
    return _guardar(fig, nombre_archivo)


# ── 10. Scatter clustering ────────────────────────────────────
def grafica_clustering(df_prod: pd.DataFrame) -> str:
    colores_cluster = {
        "Nicho Premium":      "#6c63ff",
        "Alto Volumen":       "#43e97b",
        "Económico Masivo":   "#f7971e",
        "Especializado":      "#ff6584",
    }

    fig, ax = plt.subplots(figsize=(11, 7))
    for nombre, grupo in df_prod.groupby("cluster_nombre"):
        ax.scatter(
            grupo["total_ingresos"], grupo["total_unidades"],
            c=colores_cluster.get(nombre, "#aaa"),
            label=nombre, s=100, alpha=0.75, edgecolors="white", linewidth=0.4
        )
        for _, row in grupo.iterrows():
            ax.annotate(
                row["producto"],
                (row["total_ingresos"], row["total_unidades"]),
                fontsize=6.5, color="#8b92a5",
                xytext=(4, 4), textcoords="offset points"
            )

    ax.set_title("🔍 Clustering de Productos — KMeans")
    ax.set_xlabel("Ingresos Totales (MXN $)")
    ax.set_ylabel("Unidades Vendidas")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x/1000:.0f}K"))
    ax.legend(loc="upper right", framealpha=0.3, labelcolor="#c9d1e0", fontsize=9)
    ax.grid(True)
    fig.tight_layout()
    return _guardar(fig, "clustering_productos.png")


# ── Ejecutar todas ─────────────────────────────────────────────
def generar_todas(df: pd.DataFrame, resultados_ml: dict) -> dict:
    """Genera todas las gráficas y devuelve las rutas."""
    df["total_venta"] = df["cantidad"] * df["precio"]
    df["mes"]         = pd.to_datetime(df["fecha"]).dt.month
    df["trimestre"]   = pd.to_datetime(df["fecha"]).dt.quarter

    print("\n[VISUALIZACIONES] Generando gráficas...")
    rutas = {}
    rutas["barras_categoria"]     = grafica_barras_categoria(df)
    rutas["heatmap_mes_cat"]      = grafica_heatmap_mes_categoria(df)
    rutas["heatmap_correlacion"]  = grafica_heatmap_correlacion(df)
    rutas["tendencia_mensual"]    = grafica_tendencia_mensual(df)
    rutas["scatter"]              = grafica_scatter(df)
    rutas["top_productos"]        = grafica_top_productos(df)
    rutas["region"]               = grafica_region(df)
    rutas["confusion_matrix"]     = grafica_confusion_matrix(
        resultados_ml["clasificacion"]["cm"],
        resultados_ml["clasificacion"]["clases"]
    )
    rutas["feat_imp_regresion"]   = grafica_feature_importance(
        resultados_ml["regresion"]["importancias"],
        "Importancia de Variables — Regresión",
        "feat_imp_regresion.png"
    )
    rutas["feat_imp_clasif"]      = grafica_feature_importance(
        resultados_ml["clasificacion"]["importancias"],
        "Importancia de Variables — Clasificación",
        "feat_imp_clasificacion.png"
    )
    rutas["clustering"]           = grafica_clustering(
        resultados_ml["clustering"]["df_productos"]
    )
    print(f"\n[OK] {len(rutas)} graficas guardadas en reports/graficas/")
    return rutas


if __name__ == "__main__":
    from ml.modelos import cargar_datos, ejecutar_todos
    df  = cargar_datos()
    res = ejecutar_todos(df)
    generar_todas(df, res)
