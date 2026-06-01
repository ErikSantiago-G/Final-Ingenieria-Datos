# ==============================================================
# app.py — Landing Page interactiva en Streamlit
#
# Secciones:
#   1. Hero — presentación del proyecto
#   2. Arquitectura del pipeline
#   3. KPIs ejecutivos
#   4. Análisis exploratorio (gráficas Plotly)
#   5. Modelos de Machine Learning
#   6. Cómo ejecutar el proyecto
# ==============================================================

import sys
from pathlib import Path
import warnings
warnings.filterwarnings("ignore")

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ── Rutas ──────────────────────────────────────────────────────
BASE_DIR   = Path(__file__).resolve().parent
DATA_RAW   = BASE_DIR / "data" / "raw"
sys.path.insert(0, str(BASE_DIR))

# ── Configuración de la página ─────────────────────────────────
st.set_page_config(
    page_title="Pipeline Datos E-Commerce",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── CSS personalizado — dark mode premium ─────────────────────
st.markdown("""
<style>
/* ── Importar fuente ─────────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Fira+Code:wght@400;500&display=swap');

/* ── Reset y base ────────────────────────────────── */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: linear-gradient(135deg, #0a0c14 0%, #0d1117 50%, #111827 100%);
    color: #e2e8f0;
}

/* ── Hero section ────────────────────────────────── */
.hero-container {
    background: linear-gradient(135deg,
        rgba(108,99,255,0.15) 0%,
        rgba(168,85,247,0.10) 50%,
        rgba(236,72,153,0.08) 100%);
    border: 1px solid rgba(108,99,255,0.3);
    border-radius: 20px;
    padding: 3.5rem 3rem;
    text-align: center;
    margin-bottom: 2.5rem;
    position: relative;
    overflow: hidden;
}
.hero-container::before {
    content: '';
    position: absolute;
    top: -50%;
    left: -50%;
    width: 200%;
    height: 200%;
    background: radial-gradient(ellipse at center,
        rgba(108,99,255,0.06) 0%, transparent 70%);
    pointer-events: none;
}
.hero-title {
    font-size: 3rem;
    font-weight: 800;
    background: linear-gradient(135deg, #6c63ff, #a855f7, #ec4899);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0;
    line-height: 1.2;
}
.hero-subtitle {
    font-size: 1.2rem;
    color: #94a3b8;
    margin-top: 1rem;
    font-weight: 300;
    letter-spacing: 0.02em;
}
.hero-badges {
    display: flex;
    gap: 0.75rem;
    justify-content: center;
    flex-wrap: wrap;
    margin-top: 1.5rem;
}
.badge {
    background: rgba(108,99,255,0.15);
    border: 1px solid rgba(108,99,255,0.4);
    color: #a5b4fc;
    padding: 0.3rem 0.9rem;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 500;
    letter-spacing: 0.03em;
}

/* ── Sección ─────────────────────────────────────── */
.section-title {
    font-size: 1.7rem;
    font-weight: 700;
    color: #f1f5f9;
    margin-bottom: 0.3rem;
}
.section-divider {
    height: 3px;
    background: linear-gradient(90deg, #6c63ff, #ec4899, transparent);
    border-radius: 3px;
    margin-bottom: 1.5rem;
}

/* ── Tarjeta KPI ─────────────────────────────────── */
.kpi-card {
    background: linear-gradient(135deg,
        rgba(26,29,39,0.9) 0%, rgba(30,34,48,0.9) 100%);
    border: 1px solid rgba(108,99,255,0.25);
    border-radius: 16px;
    padding: 1.5rem 1.2rem;
    text-align: center;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.kpi-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 40px rgba(108,99,255,0.2);
}
.kpi-icon {
    font-size: 2rem;
    margin-bottom: 0.5rem;
}
.kpi-value {
    font-size: 2rem;
    font-weight: 800;
    background: linear-gradient(135deg, #6c63ff, #a855f7);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
.kpi-label {
    font-size: 0.82rem;
    color: #64748b;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-top: 0.3rem;
    font-weight: 500;
}

/* ── Pipeline visual ─────────────────────────────── */
.pipeline-step {
    background: rgba(26,29,39,0.8);
    border: 1px solid rgba(108,99,255,0.2);
    border-radius: 14px;
    padding: 1.2rem 1rem;
    text-align: center;
    position: relative;
}
.pipeline-step-icon { font-size: 2rem; }
.pipeline-step-title {
    font-weight: 700;
    color: #e2e8f0;
    margin-top: 0.5rem;
    font-size: 0.95rem;
}
.pipeline-step-desc {
    font-size: 0.78rem;
    color: #64748b;
    margin-top: 0.3rem;
    line-height: 1.5;
}
.pipeline-arrow {
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.5rem;
    color: #6c63ff;
    font-weight: bold;
}

/* ── Código ──────────────────────────────────────── */
.code-block {
    background: #161b27;
    border: 1px solid #2d3245;
    border-radius: 10px;
    padding: 1rem 1.2rem;
    font-family: 'Fira Code', monospace;
    font-size: 0.85rem;
    color: #a5b4fc;
    white-space: pre-wrap;
    line-height: 1.7;
    overflow-x: auto;
}

/* ── Tabs ────────────────────────────────────────── */
.stTabs [data-baseweb="tab-list"] {
    background: rgba(26,29,39,0.8);
    border-radius: 10px;
    border: 1px solid rgba(108,99,255,0.2);
    padding: 0.3rem;
    gap: 0.3rem;
}
.stTabs [data-baseweb="tab"] {
    color: #64748b;
    border-radius: 8px;
    padding: 0.5rem 1rem;
    font-weight: 500;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #6c63ff, #a855f7) !important;
    color: #fff !important;
}

/* ── Cards de tecnología ─────────────────────────── */
.tech-card {
    background: rgba(26,29,39,0.8);
    border: 1px solid rgba(108,99,255,0.2);
    border-radius: 12px;
    padding: 1rem;
    text-align: center;
    font-size: 0.85rem;
}
.tech-card-icon { font-size: 1.8rem; }
.tech-card-name { font-weight: 600; color: #e2e8f0; margin-top: 0.4rem; }
.tech-card-rol  { font-size: 0.72rem; color: #64748b; margin-top: 0.2rem; }

/* ── Footer ──────────────────────────────────────── */
.footer {
    text-align: center;
    padding: 2rem 0;
    color: #475569;
    font-size: 0.82rem;
    border-top: 1px solid #1e2235;
    margin-top: 3rem;
}

/* ── Ocultar elementos de Streamlit ──────────────── */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 2rem; max-width: 1200px; }
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
#  CARGA DE DATOS
# ══════════════════════════════════════════════════════════════
@st.cache_data
def cargar_datos():
    archivo = DATA_RAW / "ventas_sinteticas.csv"
    if not archivo.exists():
        archivo = DATA_RAW / "ventas.csv"

    df = pd.read_csv(archivo)
    df["fecha"]       = pd.to_datetime(df["fecha"])
    df["total_venta"] = df["cantidad"] * df["precio"]
    df["mes"]         = df["fecha"].dt.month
    df["trimestre"]   = df["fecha"].dt.quarter
    df["nombre_mes"]  = df["fecha"].dt.strftime("%b")
    df["segmento"]    = pd.cut(
        df["total_venta"],
        bins=[0, 300, 1000, 5000, np.inf],
        labels=["Bajo", "Medio", "Alto", "Premium"]
    )
    return df

df = cargar_datos()

COLORS = ["#6c63ff","#a855f7","#ec4899","#f97316","#facc15",
          "#43e97b","#4facfe","#ff6584","#a18cd1","#ffecd2"]
TEMPLATE = "plotly_dark"


# ══════════════════════════════════════════════════════════════
#  1. HERO
# ══════════════════════════════════════════════════════════════
st.markdown("""
<div class="hero-container">
    <div class="hero-title">🚀 Pipeline de Ingeniería de Datos</div>
    <div class="hero-subtitle">
        Arquitectura moderna de datos para análisis de ventas E-Commerce<br>
        con PySpark · Machine Learning · Grafana · Docker
    </div>
    <div class="hero-badges">
        <span class="badge">⚡ PySpark 3.5</span>
        <span class="badge">🤖 Scikit-learn</span>
        <span class="badge">📊 Grafana</span>
        <span class="badge">🐳 Docker</span>
        <span class="badge">🔥 Prometheus</span>
        <span class="badge">📦 Parquet</span>
    </div>
</div>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
#  2. ARQUITECTURA DEL PIPELINE
# ══════════════════════════════════════════════════════════════
st.markdown('<div class="section-title">🏗️ Arquitectura del Pipeline</div>', unsafe_allow_html=True)
st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

etapas = [
    ("📥", "Fuentes de Datos", "CSV · API Pagos · CRM · BD Transaccional"),
    ("⚡", "Ingesta", "Apache Kafka · NiFi · Airbyte"),
    ("🔄", "Procesamiento", "PySpark · dbt · Bronze→Silver→Gold"),
    ("🗄️", "Almacenamiento", "Data Lake S3 · Data Warehouse Snowflake"),
    ("📊", "Visualización", "Grafana · Power BI · Streamlit"),
    ("🔍", "Monitoreo", "Prometheus · Grafana · Great Expectations"),
]

cols = st.columns(len(etapas) * 2 - 1)
for i, (icon, titulo, desc) in enumerate(etapas):
    with cols[i * 2]:
        st.markdown(f"""
        <div class="pipeline-step">
            <div class="pipeline-step-icon">{icon}</div>
            <div class="pipeline-step-title">{titulo}</div>
            <div class="pipeline-step-desc">{desc}</div>
        </div>
        """, unsafe_allow_html=True)
    if i < len(etapas) - 1:
        with cols[i * 2 + 1]:
            st.markdown('<div class="pipeline-arrow">→</div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
#  3. KPIs EJECUTIVOS
# ══════════════════════════════════════════════════════════════
st.markdown("<br>", unsafe_allow_html=True)
st.markdown('<div class="section-title">📈 KPIs Ejecutivos</div>', unsafe_allow_html=True)
st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

total_ingresos    = df["total_venta"].sum()
ticket_promedio   = df["total_venta"].mean()
total_transacc    = len(df)
unidades_vendidas = df["cantidad"].sum()
num_categorias    = df["categoria"].nunique()
num_clientes      = df["cliente_id"].nunique()

kpis = [
    ("💰", f"${total_ingresos:,.0f}", "Ingresos Totales"),
    ("🛒", f"{total_transacc:,}", "Transacciones"),
    ("🎯", f"${ticket_promedio:,.2f}", "Ticket Promedio"),
    ("📦", f"{unidades_vendidas:,}", "Unidades Vendidas"),
    ("🏷️", f"{num_categorias}", "Categorías"),
    ("👥", f"{num_clientes}", "Clientes Únicos"),
]

kpi_cols = st.columns(len(kpis))
for col, (icon, valor, label) in zip(kpi_cols, kpis):
    with col:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-icon">{icon}</div>
            <div class="kpi-value">{valor}</div>
            <div class="kpi-label">{label}</div>
        </div>
        """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
#  4. ANÁLISIS EXPLORATORIO — TABS CON PLOTLY
# ══════════════════════════════════════════════════════════════
st.markdown("<br>", unsafe_allow_html=True)
st.markdown('<div class="section-title">📊 Análisis Exploratorio</div>', unsafe_allow_html=True)
st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📂 Por Categoría",
    "🗓️ Tendencia Mensual",
    "🗺️ Por Región",
    "🔗 Correlaciones",
    "🔥 Heatmap",
])

# ── Tab 1: Por Categoría ──────────────────────────────────────
with tab1:
    c1, c2 = st.columns(2)

    agg_cat = (
        df.groupby("categoria")
        .agg(ingresos=("total_venta","sum"), ventas=("id_venta","count"))
        .sort_values("ingresos", ascending=False)
        .reset_index()
    )

    with c1:
        fig = px.bar(
            agg_cat, x="categoria", y="ingresos",
            color="categoria", color_discrete_sequence=COLORS,
            title="Ingresos por Categoría",
            template=TEMPLATE,
            labels={"ingresos": "Ingresos ($)", "categoria": ""},
        )
        fig.update_layout(showlegend=False, title_font_size=15)
        fig.update_traces(marker_line_width=0)
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        fig2 = px.pie(
            agg_cat, names="categoria", values="ingresos",
            hole=0.5, color_discrete_sequence=COLORS,
            title="Distribución de Ingresos",
            template=TEMPLATE,
        )
        fig2.update_traces(textposition="inside", textinfo="percent+label")
        fig2.update_layout(title_font_size=15, showlegend=False)
        st.plotly_chart(fig2, use_container_width=True)

    # Top productos
    top_prod = (
        df.groupby(["producto","categoria"])["total_venta"]
        .sum().nlargest(12).reset_index()
    )
    fig3 = px.bar(
        top_prod, x="total_venta", y="producto", orientation="h",
        color="categoria", color_discrete_sequence=COLORS,
        title="🏆 Top 12 Productos por Ingresos",
        template=TEMPLATE,
        labels={"total_venta": "Ingresos ($)", "producto": ""},
    )
    fig3.update_layout(yaxis={"categoryorder":"total ascending"}, title_font_size=15)
    fig3.update_traces(marker_line_width=0)
    st.plotly_chart(fig3, use_container_width=True)

# ── Tab 2: Tendencia Mensual ──────────────────────────────────
with tab2:
    mensual = (
        df.groupby(["mes","nombre_mes"])
        .agg(ingresos=("total_venta","sum"), ventas=("id_venta","count"))
        .sort_values("mes").reset_index()
    )

    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(
        go.Scatter(
            x=mensual["nombre_mes"], y=mensual["ingresos"],
            mode="lines+markers+text",
            name="Ingresos $",
            line=dict(color="#6c63ff", width=3),
            marker=dict(size=9, color="#6c63ff",
                        line=dict(color="white", width=2)),
            fill="tozeroy",
            fillcolor="rgba(108,99,255,0.12)",
            text=[f"${v/1000:.1f}K" for v in mensual["ingresos"]],
            textposition="top center",
            textfont=dict(size=10),
        ),
        secondary_y=False,
    )
    fig.add_trace(
        go.Bar(
            x=mensual["nombre_mes"], y=mensual["ventas"],
            name="Transacciones",
            marker_color="rgba(67,233,123,0.35)",
            marker_line_width=0,
        ),
        secondary_y=True,
    )
    fig.update_layout(
        template=TEMPLATE,
        title="📈 Tendencia Mensual de Ingresos y Transacciones — 2024",
        title_font_size=15,
        hovermode="x unified",
        legend=dict(orientation="h", y=1.1),
    )
    fig.update_yaxes(title_text="Ingresos ($)", secondary_y=False)
    fig.update_yaxes(title_text="Transacciones", secondary_y=True)
    st.plotly_chart(fig, use_container_width=True)

    # Crecimiento trimestral
    trim = (
        df.groupby("trimestre")["total_venta"]
        .sum().reset_index()
    )
    trim["crecimiento"] = trim["total_venta"].pct_change() * 100
    trim["Q"] = trim["trimestre"].map({1:"Q1",2:"Q2",3:"Q3",4:"Q4"})

    fig2 = px.bar(
        trim, x="Q", y="total_venta",
        color="total_venta", color_continuous_scale="Viridis",
        title="Ingresos por Trimestre",
        template=TEMPLATE,
        labels={"total_venta": "Ingresos ($)", "Q": "Trimestre"},
        text=[f"${v/1000:.0f}K" for v in trim["total_venta"]],
    )
    fig2.update_traces(textposition="outside", marker_line_width=0)
    fig2.update_layout(coloraxis_showscale=False, title_font_size=15)
    st.plotly_chart(fig2, use_container_width=True)

# ── Tab 3: Por Región ─────────────────────────────────────────
with tab3:
    agg_reg = (
        df.groupby("region")
        .agg(ingresos=("total_venta","sum"), ventas=("id_venta","count"),
             ticket=("total_venta","mean"))
        .sort_values("ingresos", ascending=False).reset_index()
    )

    c1, c2 = st.columns(2)
    with c1:
        fig = px.funnel(
            agg_reg, x="ingresos", y="region",
            color="region", color_discrete_sequence=COLORS,
            title="Embudo de Ingresos por Región",
            template=TEMPLATE,
        )
        fig.update_layout(showlegend=False, title_font_size=15)
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        fig2 = px.scatter(
            agg_reg, x="ventas", y="ingresos",
            size="ticket", color="region",
            color_discrete_sequence=COLORS,
            title="Región: Transacciones vs Ingresos (tamaño = ticket promedio)",
            template=TEMPLATE,
            labels={"ventas":"Transacciones","ingresos":"Ingresos ($)"},
            hover_data=["ticket"],
        )
        fig2.update_traces(marker_line_color="white", marker_line_width=1)
        fig2.update_layout(title_font_size=14)
        st.plotly_chart(fig2, use_container_width=True)

# ── Tab 4: Correlaciones ──────────────────────────────────────
with tab4:
    c1, c2 = st.columns(2)

    num_cols = ["cantidad", "precio", "total_venta", "mes", "trimestre"]
    corr = df[num_cols].corr().round(3)

    with c1:
        fig = go.Figure(data=go.Heatmap(
            z=corr.values,
            x=corr.columns.tolist(),
            y=corr.columns.tolist(),
            colorscale="RdBu",
            zmid=0,
            text=corr.values.round(2),
            texttemplate="%{text}",
            textfont={"size": 12},
            hoverongaps=False,
        ))
        fig.update_layout(
            template=TEMPLATE,
            title="🔗 Matriz de Correlación",
            title_font_size=15,
            height=420,
        )
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        fig2 = px.scatter(
            df.sample(min(500, len(df)), random_state=42),
            x="cantidad", y="total_venta",
            color="categoria", color_discrete_sequence=COLORS,
            title="Cantidad vs Total Venta",
            template=TEMPLATE,
            opacity=0.7,
            labels={"total_venta": "Total Venta ($)", "cantidad": "Cantidad"},
        )
        fig2.update_traces(marker=dict(size=7, line=dict(width=0)))
        fig2.update_layout(title_font_size=15, height=420)
        st.plotly_chart(fig2, use_container_width=True)

# ── Tab 5: Heatmap mes × categoría ───────────────────────────
with tab5:
    pivot = (
        df.groupby(["mes","categoria"])["total_venta"]
        .sum().unstack(fill_value=0)
    )
    meses_label = ["Ene","Feb","Mar","Abr","May","Jun",
                   "Jul","Ago","Sep","Oct","Nov","Dic"]
    pivot.index = [meses_label[m-1] for m in pivot.index]

    fig = go.Figure(data=go.Heatmap(
        z=pivot.values,
        x=pivot.columns.tolist(),
        y=pivot.index.tolist(),
        colorscale="Plasma",
        text=pivot.applymap(lambda x: f"${x:,.0f}").values,
        texttemplate="%{text}",
        textfont={"size": 9},
        hoverongaps=False,
        colorbar=dict(title="Ingresos $"),
    ))
    fig.update_layout(
        template=TEMPLATE,
        title="🔥 Heatmap de Ingresos: Mes × Categoría",
        title_font_size=15,
        height=500,
        xaxis=dict(tickangle=-35),
    )
    st.plotly_chart(fig, use_container_width=True)


# ══════════════════════════════════════════════════════════════
#  5. MODELOS DE MACHINE LEARNING
# ══════════════════════════════════════════════════════════════
st.markdown("<br>", unsafe_allow_html=True)
st.markdown('<div class="section-title">🤖 Machine Learning</div>', unsafe_allow_html=True)
st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

ml_tab1, ml_tab2, ml_tab3 = st.tabs([
    "📉 Regresión — Predicción de Ventas",
    "🏷️ Clasificación — Segmento de Venta",
    "🔍 Clustering — Segmentación de Productos",
])

# ── ML Tab 1: Regresión ───────────────────────────────────────
with ml_tab1:
    st.markdown("""
    ### Random Forest Regressor
    Predice el **total_venta** de cada transacción a partir de características
    como cantidad, precio, categoría, región y mes.
    """)

    try:
        from ml.modelos import cargar_datos as ml_cargar, modelo_regresion
        df_ml = ml_cargar()
        res_reg = modelo_regresion(df_ml)

        c1, c2, c3 = st.columns(3)
        c1.metric("📉 MAE", f"${res_reg['mae']:,.2f}", help="Error Absoluto Medio")
        c2.metric("📈 R² Score", f"{res_reg['r2']:.4f}", help="Coeficiente de determinación")
        c3.metric("🌳 Estimadores", "100 árboles")

        c1, c2 = st.columns(2)
        with c1:
            fig_imp = px.bar(
                res_reg["importancias"].reset_index(),
                x="importance", y="index", orientation="h",
                color="importance", color_continuous_scale="Purples",
                title="Importancia de Variables",
                template=TEMPLATE,
                labels={"index": "", "importance": "Importancia"},
            )
            fig_imp.update_layout(coloraxis_showscale=False,
                                  yaxis={"categoryorder": "total ascending"})
            st.plotly_chart(fig_imp, use_container_width=True)

        with c2:
            scatter_df = pd.DataFrame({
                "Real": res_reg["y_test"],
                "Predicho": res_reg["y_pred"],
            }).sample(min(300, len(res_reg["y_test"])))
            fig_scatter = px.scatter(
                scatter_df, x="Real", y="Predicho",
                opacity=0.6,
                title="Real vs Predicho",
                template=TEMPLATE,
                color_discrete_sequence=["#6c63ff"],
            )
            max_val = max(scatter_df["Real"].max(), scatter_df["Predicho"].max())
            fig_scatter.add_trace(go.Scatter(
                x=[0, max_val], y=[0, max_val],
                mode="lines", name="Perfecto",
                line=dict(color="#ec4899", dash="dash", width=2),
            ))
            st.plotly_chart(fig_scatter, use_container_width=True)
    except Exception as e:
        st.info(f"💡 Ejecuta `python -m ml.modelos` para entrenar los modelos primero.")
        st.caption(f"Detalle: {e}")

# ── ML Tab 2: Clasificación ───────────────────────────────────
with ml_tab2:
    st.markdown("""
    ### Random Forest Classifier
    Clasifica cada transacción en un segmento:
    **Bajo** · **Medio** · **Alto** · **Premium** según el total de la venta.
    """)

    try:
        from ml.modelos import modelo_clasificacion
        res_clf = modelo_clasificacion(df_ml)
        acc = res_clf["reporte"]["accuracy"]

        c1, c2, c3 = st.columns(3)
        c1.metric("🎯 Accuracy", f"{acc:.2%}")
        c2.metric("🌳 Estimadores", "100 árboles")
        c3.metric("⚖️ Estrategia", "Class-balanced")

        c1, c2 = st.columns(2)
        with c1:
            cm = res_clf["cm"]
            clases = res_clf["clases"]
            fig_cm = go.Figure(data=go.Heatmap(
                z=cm, x=clases, y=clases,
                colorscale="Blues",
                text=cm, texttemplate="%{text}",
                textfont={"size": 14},
            ))
            fig_cm.update_layout(
                template=TEMPLATE,
                title="Matriz de Confusión",
                xaxis_title="Predicho", yaxis_title="Real",
                height=380,
            )
            st.plotly_chart(fig_cm, use_container_width=True)

        with c2:
            rep = res_clf["reporte"]
            metricas_df = pd.DataFrame({
                "Clase":     clases,
                "Precision": [rep[c]["precision"] for c in clases],
                "Recall":    [rep[c]["recall"]    for c in clases],
                "F1-Score":  [rep[c]["f1-score"]  for c in clases],
            })
            fig_met = px.bar(
                metricas_df.melt(id_vars="Clase"),
                x="Clase", y="value", color="variable",
                barmode="group",
                color_discrete_sequence=["#6c63ff","#43e97b","#ec4899"],
                title="Métricas por Clase",
                template=TEMPLATE,
                labels={"value":"Score","variable":"Métrica"},
            )
            fig_met.update_traces(marker_line_width=0)
            fig_met.update_layout(height=380)
            st.plotly_chart(fig_met, use_container_width=True)
    except Exception as e:
        st.info("💡 Ejecuta `python -m ml.modelos` para entrenar los modelos primero.")
        st.caption(f"Detalle: {e}")

# ── ML Tab 3: Clustering ──────────────────────────────────────
with ml_tab3:
    st.markdown("""
    ### KMeans Clustering
    Agrupa los productos en **4 clusters** según su comportamiento de ventas:
    ingresos totales, unidades vendidas, número de transacciones y precio promedio.
    """)

    try:
        from ml.modelos import modelo_clustering
        res_clust = modelo_clustering(df_ml)
        df_prod   = res_clust["df_productos"]

        c1, c2 = st.columns(3)[:2]
        c1.metric("🔍 Clusters", res_clust["n_clusters"])
        c2.metric("📐 Silhouette Score", f"{res_clust['silhouette']:.4f}")

        cluster_colors = {
            "Nicho Premium":    "#6c63ff",
            "Alto Volumen":     "#43e97b",
            "Económico Masivo": "#f97316",
            "Especializado":    "#ec4899",
        }

        fig_clust = px.scatter(
            df_prod,
            x="total_ingresos", y="total_unidades",
            color="cluster_nombre",
            size="num_ventas",
            hover_data=["producto","precio_promedio"],
            color_discrete_map=cluster_colors,
            title="🔍 Clusters de Productos (tamaño = nº ventas)",
            template=TEMPLATE,
            labels={
                "total_ingresos":  "Ingresos Totales ($)",
                "total_unidades":  "Unidades Vendidas",
                "cluster_nombre":  "Cluster",
            },
        )
        fig_clust.update_traces(
            marker=dict(line=dict(color="white", width=1)), opacity=0.85
        )
        fig_clust.update_layout(height=480, title_font_size=15)
        st.plotly_chart(fig_clust, use_container_width=True)

        # Tabla resumen por cluster
        st.subheader("Resumen por Cluster")
        resumen = (
            df_prod.groupby("cluster_nombre")
            .agg(
                productos=("producto","count"),
                ingresos_total=("total_ingresos","sum"),
                precio_promedio=("precio_promedio","mean"),
            )
            .round(2).reset_index()
            .rename(columns={"cluster_nombre":"Cluster","productos":"Productos",
                             "ingresos_total":"Ingresos Totales $",
                             "precio_promedio":"Precio Promedio $"})
        )
        st.dataframe(resumen, use_container_width=True, hide_index=True)
    except Exception as e:
        st.info("💡 Ejecuta `python -m ml.modelos` para entrenar los modelos primero.")
        st.caption(f"Detalle: {e}")


# ══════════════════════════════════════════════════════════════
#  6. STACK TECNOLÓGICO
# ══════════════════════════════════════════════════════════════
st.markdown("<br>", unsafe_allow_html=True)
st.markdown('<div class="section-title">🛠️ Stack Tecnológico</div>', unsafe_allow_html=True)
st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

tecnologias = [
    ("⚡", "PySpark 3.5",   "Motor de procesamiento distribuido"),
    ("🐍", "Python 3.10+",  "Lenguaje principal"),
    ("📊", "Grafana",        "Dashboards & monitoreo"),
    ("🔥", "Prometheus",     "Recolección de métricas"),
    ("🐳", "Docker",         "Contenedorización"),
    ("🤖", "Scikit-learn",   "Modelos de ML"),
    ("📈", "Plotly",         "Visualizaciones interactivas"),
    ("🚀", "Streamlit",      "Landing page interactiva"),
    ("📦", "Parquet",        "Almacenamiento columnar"),
    ("📋", "Faker + Numpy",  "Generación de datos sintéticos"),
]

tech_cols = st.columns(5)
for i, (icon, nombre, rol) in enumerate(tecnologias):
    with tech_cols[i % 5]:
        st.markdown(f"""
        <div class="tech-card">
            <div class="tech-card-icon">{icon}</div>
            <div class="tech-card-name">{nombre}</div>
            <div class="tech-card-rol">{rol}</div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
#  7. CÓMO EJECUTAR
# ══════════════════════════════════════════════════════════════
st.markdown('<div class="section-title">🚀 Cómo Ejecutar el Proyecto</div>', unsafe_allow_html=True)
st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    st.markdown("#### ① Instalar dependencias")
    st.code("pip install -r requirements.txt", language="bash")

    st.markdown("#### ② Generar datos sintéticos")
    st.code("python data/generar_sinteticos.py", language="bash")

    st.markdown("#### ③ Ejecutar el pipeline PySpark")
    st.code("python -m pipeline.main", language="bash")

with col2:
    st.markdown("#### ④ Entrenar modelos de ML")
    st.code("python -m ml.modelos", language="bash")

    st.markdown("#### ⑤ Iniciar la landing page")
    st.code("streamlit run app.py", language="bash")

    st.markdown("#### ⑥ Levantar el stack Docker")
    st.code("docker-compose up -d\n# Grafana → http://localhost:3000", language="bash")


# ══════════════════════════════════════════════════════════════
#  8. DATOS EN VIVO (exploración)
# ══════════════════════════════════════════════════════════════
st.markdown("<br>", unsafe_allow_html=True)
with st.expander("🔎 Explorar datos en tiempo real", expanded=False):
    col_f1, col_f2, col_f3 = st.columns(3)
    with col_f1:
        cats = st.multiselect(
            "Categorías", df["categoria"].unique().tolist(),
            default=df["categoria"].unique().tolist()
        )
    with col_f2:
        regs = st.multiselect(
            "Regiones", df["region"].unique().tolist(),
            default=df["region"].unique().tolist()
        )
    with col_f3:
        rango = st.slider("Rango de precio ($)", 0, int(df["precio"].max()),
                          (0, int(df["precio"].max())))

    df_filtrado = df[
        df["categoria"].isin(cats) &
        df["region"].isin(regs) &
        df["precio"].between(rango[0], rango[1])
    ]

    st.metric("Registros filtrados", f"{len(df_filtrado):,}", f"{len(df_filtrado)/len(df)*100:.1f}% del total")
    st.dataframe(
        df_filtrado[["id_venta","producto","categoria","cantidad","precio",
                     "total_venta","fecha","region","segmento"]].head(100),
        use_container_width=True, hide_index=True,
    )


# ── Footer ─────────────────────────────────────────────────────
st.markdown("""
<div class="footer">
    🚀 Pipeline de Ingeniería de Datos E-Commerce &nbsp;·&nbsp;
    Construido con PySpark · Scikit-learn · Grafana · Streamlit &nbsp;·&nbsp;
    2024
</div>
""", unsafe_allow_html=True)
