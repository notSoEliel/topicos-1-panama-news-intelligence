# Contratos de Datos

Fecha de referencia: 3 de julio de 2026.

## `PipelineResult`

Definido en `src/pipeline.py`.

| Campo | Tipo | Significado |
|---|---|---|
| `df` | `pandas.DataFrame` | Dataset final enriquecido. |
| `trace` | `list[str]` | Registro de pasos ejecutados. |
| `mode` | `str` | `demo/offline` o `live scraping`. |
| `analysis_mode` | `str` | Metodo real de analisis usado: Groq, Ollama o heuristica. |
| `ml_metrics` | `dict` | k seleccionado, silhouette, inercia, features y tamanos de cluster. |
| `powerbi_manifest` | `dict` | Rutas, tablas y modo del snapshot exportado para Power BI. |

## Articulo normalizado

Producido por `normalize_article` en `src/normalize.py`.

| Columna | Significado |
|---|---|
| `title` | Titulo limpio. |
| `source` | Nombre del medio. |
| `source_key` | Identificador interno del medio. |
| `url` | URL canonical o URL de origen. |
| `canonical_url` | URL canonica. |
| `published_at` | Fecha ISO parseada. |
| `category_original` | Seccion original o inferida. |
| `author` | Autor o `Redaccion`. |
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
| `criticality` | `baja`, `media` o `alta`. |
| `risk_score` | Indice de riesgo de 0 a 100. |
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

## Salidas de evidencia

- `data/analysis/ml_metrics.json`: metricas del modelo KMeans.
- `data/analysis/cluster_assignments.csv`: asignacion de noticias a clusters.
- `data/powerbi/`: FactNews, dimensiones, metricas ML, snapshot y workbook para Power BI.
