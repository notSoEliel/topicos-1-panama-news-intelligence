# Contratos de Datos

Fecha de referencia: 18 de julio de 2026.

## `PipelineResult`

Definido en `src/pipeline.py`.

| Campo | Tipo | Significado |
|---|---|---|
| `df` | `pandas.DataFrame` | Dataset final enriquecido. |
| `trace` | `list[str]` | Registro de pasos ejecutados. |
| `mode` | `str` | `live scraping` por defecto; `demo/offline` solo cuando se solicita explícitamente. |
| `analysis_mode` | `str` | Metodo real de analisis usado: Groq, Ollama o heuristica. |
| `ml_metrics` | `dict` | k seleccionado, silhouette, inercia, features y tamanos de cluster. |
| `llm_insight` | `dict` | Lectura ejecutiva, proveedor, preguntas sugeridas y `evidence_article_keys`. |
| `powerbi_manifest` | `dict` | Rutas, tablas y modo del snapshot exportado para Power BI. |
| `run_id` | `str` | Identificador único de la corrida, visible en trace y Power BI. |
| `source_coverage` | `pandas.DataFrame` | Articulos, frescura, ventana y estado por fuente. |
| `validation` | `dict` | Gates que determinan si la corrida puede publicarse. |

## Articulo normalizado

Producido por `normalize_article` en `src/normalize.py`.

| Columna | Significado |
|---|---|
| `title` | Titulo limpio. |
| `source` | Nombre del medio. |
| `source_key` | Identificador interno del medio. |
| `url` | URL canonical o URL de origen. |
| `canonical_url` | URL canonica. |
| `published_at_utc` | Fecha normalizada a UTC. |
| `published_at_panama` | Fecha convertida a la zona horaria de Panama. |
| `category_original` | Seccion original o inferida. |
| `author` | Autor normalizado; conserva el nombre si existe, usa `Redaccion`/`AFP` para bylines editoriales y `No identificado` si el medio no expone autor usable. |
| `text` | Cuerpo textual. |
| `description` | Meta description u Open Graph description. |
| `image` | Imagen Open Graph cuando existe. |
| `extraction_method` | Metodo de extraccion, por ejemplo `scrapy_sitemap_spider:telemetro`. |
| `word_count` | Conteo aproximado de palabras. |

## Campos analiticos

Agregados por `enrich_articles`.

| Columna | Significado |
|---|---|
| `category` | Categoria normalizada: Politica, Economia, Seguridad, etc. |
| `sentiment` | `positivo`, `neutral` o `negativo`. |
| `sentiment_score` | Puntaje numerico de -1 a 1. |
| `criticality` | `bajo`, `moderado`, `alto` o `critico`. |
| `risk_score` | Indice de riesgo de 0 a 100. |
| `severity_score`, `urgency_score`, `panama_relevance_score`, `affected_scope_score` | Componentes auditables del riesgo, siempre en escala explícita 0–100 bajo `risk_contract_version = risk-v2-0-100`; payloads ambiguos se rechazan. |
| `risk_contract_version`, `score_scale` | Contrato y escala declarada de los componentes analíticos. |
| `alert_priority` | `P1`, `P2`, `P3` o `informativa`. |
| `has_priority_alert` | Verdadero para P1/P2. |
| `requires_human_review` | Marca de revisión humana para P1/P2. |
| `article_key` | Identidad estable de la URL canonica. |
| `topics` | Lista de temas detectados. |
| `topics_text` | Temas como texto para UI. |
| `summary` | Resumen de la noticia. |
| `alert_reason` | Motivo corto para alerta. |
| `analysis_reason` | Explicacion de evidencia usada. |
| `analysis_method` | Groq, Ollama o heuristica. |

## Campos semanticos

Agregados por `add_semantic_features`.

| Columna | Significado |
|---|---|
| `cluster_id` | ID numerico de cluster KMeans. |
| `cluster_label` | Etiqueta visible del cluster. |
| `cluster_keywords` | Keywords TF-IDF representativas. |
| `similar_articles` | Titulos similares segun similitud coseno. |
| `semantic_score` | Mayor similitud contra otra noticia. |
| `is_possible_duplicate` | `True` si `semantic_score >= 0.72`. |
| `max_duplicate_similarity` | Mayor similitud coseno observada. |
| `novelty_score` | Novedad derivada de la similitud. |

## Salidas de evidencia

- `data/analysis/ml_metrics.json`: metricas del modelo KMeans.
- `data/analysis/cluster_assignments.csv`: asignacion de noticias a clusters.
- `data/powerbi/`: FactNews, dimensiones, metricas ML, snapshot y workbook para Power BI.
- `data/runs/<run_id>/`: `articles.csv`, `source_coverage.csv`, `ml_metrics.json`,
  `llm_insight.json`, `trace.json` y `manifest.json` de la corrida live.

## Historico Power BI

`FactNews` contiene el corte actual y marca sus filas con `is_latest_published = True`. El histórico completo de observaciones se exporta aparte en `FactNewsHistory.csv`; los dashboards ejecutivos no deben mezclarlo con el snapshot activo. `InsightEvidence` normaliza los vínculos entre insights LLM y artículos.

## Contrato de publicación Snowflake

El paquete canónico debe contener las tablas declaradas en
`src/storage/schema.py`. Las columnas se validan antes de cargar; una columna
desconocida bloquea la publicación. Las tablas con `pipeline_run_id` se limpian
por la misma corrida al reprocesar, mientras las dimensiones y el histórico se
reconstruyen según el contrato del paquete.

La publicación actual ejecuta `commit()`/`rollback()`, pero todavía debe
verificarse explícitamente con `autocommit=False` antes de afirmar atomicidad
multi-tabla en producción.
