# Dependencias y Uso Real

Fecha de referencia: 18 de julio de 2026.

Este documento explica las dependencias declaradas en `pyproject.toml`, su razon tecnica y donde se usan dentro del proyecto.

## Resumen

| Paquete | Versión mínima | Uso principal | Archivos principales |
|---|---:|---|---|
| `streamlit` | 1.58.0 | Interfaz de usuario y dashboard | `main.py`, `src/ui/*` |
| `pandas` | 3.0.3 | DataFrames, CSV, agregaciones y contratos tabulares | `src/pipeline.py`, `src/ingestion/run_scrapy.py`, `src/charts.py`, `src/analysis/semantic.py` |
| `plotly` | 6.8.0 | Gráficos interactivos del dashboard | `src/charts.py`, `main.py` |
| `scrapy` | 2.16.0 | Motor de scraping, robots.txt, sitemaps, cache y spiders | `src/ingestion/*` |
| `groq` | 1.5.0 | Proveedor LLM principal para análisis de noticias | `src/analysis/llm.py`, `src/analysis/data_assistant.py` |
| `requests` | 2.34.2 | Ollama local y auditoría HTTP de fuentes | `src/analysis/llm.py`, `src/audit/run_source_audit.py` |
| `python-dotenv` | 1.2.2 | Carga de variables de entorno desde `.env` | `src/analysis/llm.py` |
| `scikit-learn` | 1.9.0 | TF-IDF, similitud coseno y KMeans | `src/analysis/semantic.py` |
| `python-dateutil` | 2.9.0.post0 | Parseo robusto de fechas heterogéneas | `src/normalize.py` |
| `openpyxl` | 3.1.5 | Workbook con tablas importables en Power BI web | `src/powerbi/export.py` |
| `snowflake-connector-python` | 3.17.0 | Sesión, healthcheck y publicación tipada en Snowflake | `src/storage/snowflake.py` |
| `keyring` | 25.6.0 | Soporte de credenciales del conector cuando el entorno lo habilita | dependencia de runtime |
| `pytest` | 8.0.0 | Pruebas de contratos y regresión | grupo `dev`, `tests/` |

## Detalle

Las versiones son mínimos declarados en `pyproject.toml`; `uv.lock` fija la
resolución concreta usada en una instalación reproducible.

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

### `snowflake-connector-python`

`SnowflakeRepository` crea o verifica el esquema, aplica el mapa explícito de
tipos de `src/storage/schema.py`, carga los CSV canónicos mediante
`write_pandas` y registra la publicación en `_PUBLISH_LOG`. La autenticación
predeterminada es `externalbrowser`; la contraseña no forma parte del
repositorio.

### `keyring` y `pytest`

`keyring` es una dependencia de soporte del conector y no sustituye la
configuración explícita de `.env`. `pytest` vive en el grupo de desarrollo y se
ejecuta con `uv run python -m pytest -q`.
