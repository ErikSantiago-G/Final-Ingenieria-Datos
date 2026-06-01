# 🚀 Pipeline de Ingeniería de Datos — E-Commerce

Pipeline completo de procesamiento de datos de ventas construido con **PySpark**, **Grafana** y **Docker**. Desarrollado como proyecto final del curso de Ingeniería de Datos.

---

## 📁 Estructura del Proyecto

```
Final Ingenieria de datos/
│
├── 📂 data/
│   ├── raw/
│   │   └── ventas.csv              # Datos de entrada (55 registros de ventas)
│   └── processed/                  # ← generado por el pipeline (Parquet)
│
├── 📂 pipeline/
│   ├── __init__.py
│   ├── config.py                   # Configuración central de rutas y parámetros
│   ├── ingesta.py                  # Etapa 1: carga y validación del CSV
│   ├── procesamiento.py            # Etapa 2: transformaciones PySpark y KPIs
│   ├── almacenamiento.py           # Etapa 3: guardado en Parquet, CSV y JSON
│   └── main.py                     # Orquestador principal del pipeline
│
├── 📂 grafana/
│   ├── dashboards/
│   │   └── pipeline_ventas.json    # Dashboard preconfigurado
│   └── provisioning/
│       ├── datasources/
│       │   └── datasource.yml      # Prometheus como fuente de datos
│       └── dashboards/
│           └── dashboard.yml       # Aprovisionamiento automático
│
├── 📂 prometheus/
│   └── prometheus.yml              # Configuración de scraping de métricas
│
├── 📂 reports/                     # ← generado por el pipeline
├── 📂 logs/                        # ← generado por el pipeline
│
├── docker-compose.yml              # Stack: Spark + Prometheus + Grafana
├── requirements.txt                # Dependencias Python
├── .gitignore
└── README.md
```

---

## 🏗️ Arquitectura del Pipeline

```
┌─────────────┐     ┌──────────────┐     ┌───────────────────┐
│  ventas.csv │────▶│   INGESTA    │────▶│  PROCESAMIENTO    │
│  (Raw Data) │     │  (ingesta.py)│     │ (procesamiento.py)│
└─────────────┘     └──────────────┘     └────────┬──────────┘
                                                   │
                    ┌──────────────────────────────▼──────────┐
                    │           ALMACENAMIENTO                 │
                    │  Parquet (particionado) · CSV · JSON    │
                    └──────────────────────────────┬──────────┘
                                                   │
               ┌───────────────────────────────────▼──────────┐
               │              VISUALIZACIÓN                    │
               │     Grafana Dashboards  ·  Prometheus        │
               └───────────────────────────────────────────────┘
```

---

## ⚙️ Requisitos

### Opción A — Ejecución local (sin Docker)

| Requisito | Versión mínima |
|-----------|---------------|
| Python    | 3.10+         |
| Java (JDK)| 11 o 17       |
| PySpark   | 3.5+          |

### Opción B — Ejecución con Docker

| Requisito     | Versión |
|---------------|---------|
| Docker        | 20+     |
| Docker Compose| 2+      |

---

## 🚀 Instalación y Ejecución

### 1. Clonar el repositorio

```bash
git clone https://github.com/TU_USUARIO/pipeline-ecommerce-datos.git
cd "pipeline-ecommerce-datos"
```

### 2. Opción A — Ejecutar localmente

```bash
# Crear entorno virtual
python -m venv .venv

# Activar (Windows)
.venv\Scripts\activate

# Activar (Linux/Mac)
source .venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt

# Ejecutar el pipeline
python -m pipeline.main
```

### 3. Opción B — Ejecutar con Docker Compose

```bash
# Levantar todo el stack
docker-compose up -d

# Ver logs del pipeline
docker-compose logs -f spark-master

# Acceder a las interfaces:
#   Spark UI   → http://localhost:8080
#   Grafana    → http://localhost:3000  (admin / admin123)
#   Prometheus → http://localhost:9090
```

---

## 📊 ¿Qué hace el pipeline?

### Etapa 1 — Ingesta (`ingesta.py`)
- Carga `ventas.csv` con esquema tipado explícito
- Aplica validaciones de calidad de datos (nulos, rangos inválidos)
- Reporta métricas de calidad: total, válidos, rechazados y % calidad

### Etapa 2 — Procesamiento (`procesamiento.py`)
- Calcula **`total_venta = cantidad × precio`** *(requerimiento principal)*
- Extrae dimensiones temporales: año, mes, trimestre, nombre del mes
- Clasifica ventas por segmento: `Bajo / Medio / Alto / Premium`
- Genera 5 reportes analíticos:
  - Ventas por categoría
  - Tendencia mensual
  - Ventas por región
  - Top 10 productos
  - Crecimiento trimestral (con Window Functions)

### Etapa 3 — Almacenamiento (`almacenamiento.py`)
- Guarda datos completos en **Parquet particionado** por `anio/mes`
- Exporta todos los reportes en Parquet independientes
- Genera `kpis.json` con métricas ejecutivas
- Exporta reporte CSV compatible con Excel y Power BI

---

## 📈 KPIs generados

| Métrica              | Descripción                                   |
|----------------------|-----------------------------------------------|
| `total_transacciones`| Número total de ventas procesadas             |
| `ingresos_totales`   | Suma total de `total_venta`                   |
| `ticket_promedio`    | Promedio de ingresos por transacción          |
| `venta_maxima`       | Transacción de mayor valor                    |
| `venta_minima`       | Transacción de menor valor                    |
| `unidades_vendidas`  | Total de unidades despachadas                 |

---

## 📦 Salidas del pipeline

```
data/processed/ventas_procesadas/     ← Parquet principal (particionado)
    └── anio=2024/
        └── mes=1/  mes=2/ ... mes=12/

reports/
    ├── ventas_por_categoria/         ← Parquet por categoría
    ├── ventas_mensuales/             ← Parquet tendencia mensual
    ├── ventas_por_region/            ← Parquet por región
    ├── top_productos/                ← Parquet top 10 productos
    ├── tendencia_trimestral/         ← Parquet con % crecimiento
    ├── reporte_ventas.csv            ← CSV para Excel/Power BI
    └── kpis.json                     ← KPIs en formato JSON

logs/
    └── pipeline_YYYYMMDD_HHMMSS.log  ← Log de ejecución
```

---

## 🖥️ Monitoreo con Grafana

Al levantar el stack con Docker Compose, Grafana estará disponible en:

> **http://localhost:3000** — usuario: `admin` / contraseña: `admin123`

El dashboard **"Pipeline Ventas E-Commerce"** se carga automáticamente e incluye:

- 📊 **Calidad de datos** — % de registros válidos
- ⏱️ **Duración del pipeline** — tiempo de ejecución
- 💾 **Uso de memoria** — RSS y virtual memory en el tiempo
- 🔄 **HTTP Requests** — actividad de Prometheus
- 🟢 **Targets activos** — estado de los servicios monitoreados

---

## 🧪 Estructura del CSV de entrada

```csv
id_venta,producto,categoria,cantidad,precio,fecha,region,cliente_id
1,Laptop Pro 15,Electronica,2,2500.00,2024-01-05,CDMX,C001
2,Mouse Inalambrico,Accesorios,5,50.00,2024-01-07,Guadalajara,C002
...
```

| Campo       | Tipo    | Descripción                        |
|-------------|---------|------------------------------------|
| `id_venta`  | Integer | Identificador único de la venta    |
| `producto`  | String  | Nombre del producto                |
| `categoria` | String  | Categoría del producto             |
| `cantidad`  | Integer | Unidades vendidas                  |
| `precio`    | Double  | Precio unitario en pesos           |
| `fecha`     | Date    | Fecha de la venta (YYYY-MM-DD)     |
| `region`    | String  | Ciudad/región del cliente          |
| `cliente_id`| String  | Identificador del cliente          |

---

## 👨‍💻 Tecnologías utilizadas

| Tecnología      | Rol en el proyecto                        |
|-----------------|-------------------------------------------|
| **PySpark 3.5** | Motor de procesamiento distribuido        |
| **Apache Spark**| Backend de cómputo para transformaciones  |
| **Grafana**     | Visualización y dashboards de monitoreo   |
| **Prometheus**  | Recolección de métricas del sistema       |
| **Docker**      | Contenedorización y despliegue            |
| **Parquet**     | Formato columnar de almacenamiento        |
| **Python 3.10+**| Lenguaje principal del proyecto           |

---

## 📝 Licencia

MIT License — libre para uso académico y comercial.
