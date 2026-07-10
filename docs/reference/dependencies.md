# Dependencias y Uso Real

Fecha de referencia: 3 de julio de 2026.

Este documento explica las dependencias declaradas en `pyproject.toml`, su razon tecnica y donde se usan dentro del proyecto.

## Resumen

| Dependencia | Uso principal | Archivos principales |
|---|---|---|
| `streamlit` | Interfaz de usuario y dashboard | `main.py`, `src/ui/*` |
| `pandas` | DataFrames, CSV, agregaciones y contratos tabulares | `src/pipeline.py`, `src/ingestion/run_scrapy.py`, `src/charts.py`, `src/analysis/semantic.py` |
| `plotly` | Graficos interactivos del dashboard | `src/charts.py`, `main.py` |
| `scrapy` | Motor profesional de scraping, robots.txt, sitemaps, cache y spiders | `src/ingestion/*` |
| `groq` | Proveedor LLM principal para analisis de noticias | `src/analysis/llm.py` |
| `requests` | Ollama local y auditoria HTTP de fuentes | `src/analysis/llm.py`, `src/audit/run_source_audit.py` |
| `python-dotenv` | Carga de variables de entorno desde `.env` | `src/analysis/llm.py` |
| `scikit-learn` | TF-IDF, similitud coseno y KMeans | `src/analysis/semantic.py` |
| `python-dateutil` | Parseo robusto de fechas heterogeneas | `src/normalize.py` |
| `openpyxl` | Generacion del workbook con tablas importables en Power BI web | `src/powerbi/export.py` |

## Detalle

### `streamlit`

Construye la experiencia interactiva. En `main.py` define controles, pantalla previa, estado progresivo de ejecucion, filtros, metricas, pestanas y tablas.

### `scrapy`

Se usa como motor principal de ingesta. Aporta respeto a `robots.txt`, cache HTTP, control de concurrencia, delays, retries limitados y estructura de spiders. La configuracion esta en `src/ingestion/settings.py`; el spider principal esta en `src/ingestion/spiders/news_spider.py`.

### `groq`

Es el proveedor principal de LLM. `src/analysis/llm.py` usa `Groq` con `response_format={"type": "json_object"}`, temperatura 0 y schema explicito en el prompt.

### `scikit-learn`

Implementa la capa de ML/NLP semantico: `TfidfVectorizer`, `cosine_similarity` y `KMeans`. Estos componentes convierten texto en representaciones numericas, agrupan noticias por similitud y detectan posibles duplicados o cobertura parecida.

## Dependencias que no son base

El proyecto no usa `feedparser` como fallback RSS ni `beautifulsoup4` como motor de scraping. La decision es intencional: el pipeline se basa en auditoria, sitemaps y Scrapy.

`openpyxl` se usa para generar `data/powerbi/panama_news_powerbi.xlsx` con una hoja y tabla por entidad del modelo estrella. Los CSV individuales se conservan para inspeccion y reproducibilidad.
