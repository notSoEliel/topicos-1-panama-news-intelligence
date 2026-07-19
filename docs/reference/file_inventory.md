# Inventario de Archivos

Fecha de referencia: 18 de julio de 2026.

## Raiz

| Archivo | Funcion |
|---|---|
| `main.py` | Dashboard Streamlit. Controla la pantalla previa, ejecucion manual, filtros, metricas, graficos, noticias, estado por fuente y trace log. |
| `pyproject.toml` | Define nombre del proyecto, version, Python requerido y dependencias. |
| `uv.lock` | Bloqueo de dependencias para reproducibilidad con `uv`. |
| `.env.example` | Plantilla de variables para Groq y Ollama. |
| `README.md` | Entrada rapida: ejecucion, documentacion, scraping, pruebas y variables. |
| `docs/README.md` | Índice canónico de documentación, prioridades de lectura y reglas de precedencia. |

## `src/`

| Archivo | Funcion |
|---|---|
| `src/pipeline.py` | Orquestador principal. Ejecuta modo demo/offline o live scraping, llama analisis LLM/fallback, agrega NLP semantico y genera el snapshot Power BI. |
| `src/normalize.py` | Limpia texto, repara mojibake, parsea fechas y normaliza articulos a un contrato comun. |
| `src/identity.py` | Genera identidades estables de artículos y observaciones históricas. |
| `src/run_store.py` | Archiva corridas live, conserva historial y publica paquetes validados; el modo demo se rechaza en cualquier ruta de publicación. |
| `src/charts.py` | Construye graficos Plotly: riesgo por fuente, matriz fuente-categoria-sentimiento, clusters y temas emergentes. |

## `src/audit/`

| Archivo | Funcion |
|---|---|
| `source_candidates.py` | Lista candidatos de medios panamenos para auditoria. |
| `run_source_audit.py` | Consulta robots.txt, sitemaps, muestras de articulos, metadatos estructurados y genera evidencia local. |

## `src/ingestion/`

| Archivo | Funcion |
|---|---|
| `sources.py` | Fuentes aprobadas, sitemaps, secciones, patrones URL y selectores por medio. |
| `settings.py` | Configuracion Scrapy: robots, user-agent, delays, cache, timeout, concurrencia y retries. |
| `run_scrapy.py` | Lanza una corrida Scrapy en un proceso hijo aislado y exporta `data/processed/live_articles.csv`; el aislamiento permite repetir corridas desde Streamlit sin reiniciar el reactor Twisted. |
| `scrapy_worker.py` | Worker de una sola corrida: configura `CrawlerProcess`, ejecuta el spider aprobado y termina el proceso para liberar Twisted. |
| `spiders/news_spider.py` | Spider basado en sitemaps auditados. Filtra URLs, extrae metadatos y texto, normaliza articulos. |

## `src/analysis/`

| Archivo | Funcion |
|---|---|
| `llm.py` | Groq principal, Ollama fallback, heuristica final, prompt JSON, validacion y coercion de salidas. |
| `heuristics.py` | Clasificacion local explicable por palabras clave: categoria, sentimiento, criticidad, riesgo y temas. |
| `semantic.py` | ML/NLP semantico con TF-IDF, silhouette score, KMeans, keywords, similares y posibles duplicados. |
| `data_assistant.py` | Planes de consulta seguros con Groq/Ollama, busqueda por entidad, ejecucion Pandas y respuestas fundamentadas en evidencia. |
| `alerts.py` | Construye alertas criticas y tabla de estado por fuente. |

## `src/powerbi/`

| Archivo | Funcion |
|---|---|
| `export.py` | Construye FactNews, dimensiones, workbook Excel, CSVs, metricas ML, historial y metadata del snapshot. |

## `src/storage/`

| Archivo | Funcion |
|---|---|
| `src/storage/schema.py` | Declara el mapa de columnas permitidas y tipos Snowflake por tabla; rechaza columnas desconocidas. |
| `src/storage/snowflake.py` | `SnowflakeConfig`, conexión, healthcheck, creación de esquema/tablas, carga con `write_pandas`, limpieza idempotente por corrida y `_PUBLISH_LOG`. |

## `src/ui/`

| Archivo | Funcion |
|---|---|
| `styles.py` | Tema visual Midnight Luxury Newsroom. |
| `components.py` | Componentes Streamlit reutilizables: hero, alertas, tarjetas de noticias y trace log. |

## `scripts/` y `tests/`

| Ruta | Funcion |
|---|---|
| `scripts/regenerate_snapshot.sh` | Ejecuta auditoría, scraping, reproceso y generación del paquete reproducible. |
| `scripts/reprocess_archived_runs.py` | Reprocesa corridas archivadas y publica un corte controlado. |
| `scripts/snowflake_healthcheck.py` | Comprueba cuenta, usuario, warehouse, base y esquema Snowflake. |
| `scripts/validate_deliverable.py` | Verifica tablas, manifest, relaciones, historial y evidencia Power BI. |
| `tests/` | Contratos de riesgo, fechas Panamá, dimensiones Power BI, clustering, identificadores y generación de fichas de fuentes. |

## `data/`

| Ruta | Funcion |
|---|---|
| `data/demo/noticias_demo.csv` | Dataset explicito para modo demo/offline. |
| `data/audit/source_scores.csv` | Puntajes de auditoria de fuentes. |
| `data/audit/sitemap_samples/` | Evidencia local de sitemaps revisados. |
| `data/raw/live_articles.jsonl` | Salida cruda del scraping vivo. |
| `data/processed/live_articles.csv` | Salida tabular procesada del scraping vivo. |
| `data/analysis/` | Metricas KMeans y asignaciones de noticias a clusters. |
| `data/runs/<run_id>/` | Evidencia local por corrida: artículos, cobertura, métricas, insight, trace y manifest. |
| `data/powerbi/` | Workbook, tablas del modelo estrella, métricas, evidencia LLM y manifest para Power BI. |
