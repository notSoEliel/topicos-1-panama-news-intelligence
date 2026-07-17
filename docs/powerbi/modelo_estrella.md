# Modelo estrella

La tabla central es `FactNews`: una fila representa una noticia aceptada por el spider y analizada en el snapshot actual. El histórico completo se conserva fuera del workbook en `FactNewsHistory.csv` para auditoría, no se mezcla con los KPIs del reporte.

```mermaid
flowchart TD
  F[FactNews] --> D1[DimDate]
  F --> D2[DimSource]
  F --> D3[DimCategory]
  F --> D4[DimSentiment]
  F --> D5[DimCriticality]
  F --> D6[DimCluster]
  F --> D7[DimAnalysisMethod]
  F --> D8[DimAlertPriority]
  F --> R[DimRun]
  SR[FactSourceRun] --> R
  SR --> D2
  LI[LLMInsights] --> IE[InsightEvidence]
  F --> IE
```

Relaciones, todas de uno a muchos desde la dimension hacia la fact:

- `DimDate[date_key]` -> `FactNews[date_key]`
- `DimSource[source_key]` -> `FactNews[source_key]`
- `DimCategory[category_key]` -> `FactNews[category_key]`
- `DimSentiment[sentiment_key]` -> `FactNews[sentiment_key]`
- `DimCriticality[criticality_key]` -> `FactNews[criticality_key]`
- `DimCluster[cluster_key]` -> `FactNews[cluster_key]`
- `DimAnalysisMethod[analysis_method_key]` -> `FactNews[analysis_method_key]`
- `DimAlertPriority[alert_priority_key]` -> `FactNews[alert_priority_key]`
- `DimRun[pipeline_run_id]` -> `FactNews[pipeline_run_id]`
- `DimRun[pipeline_run_id]` -> `FactSourceRun[pipeline_run_id]`
- `DimSource[source_key]` -> `FactSourceRun[source_key]`
- `LLMInsights[insight_id]` -> `InsightEvidence[insight_id]`
- `FactNews[article_key]` -> `InsightEvidence[article_key]`

`MLModelMetrics`, `SnapshotInfo` y `LLMInsights` son tablas de contexto para mostrar calidad, origen y explicación del corte sin crear rutas ambiguas. `InsightEvidence` tiene granularidad insight-artículo-run y conecta los insights con `FactNews` sin texto concatenado. `FactSourceRun` tiene granularidad fuente por corrida y permite analizar frescura sin mezclarla con el volumen de noticias.

Las columnas `*_key` son claves naturales de cada dominio, no etiquetas duplicadas por error: `source_key` solo se relaciona con la fuente y `category_key` solo con la categoría. Aunque una clave y su etiqueta puedan tener el mismo texto (por ejemplo, `Seguridad`), pertenecen a dimensiones distintas y no deben relacionarse entre sí. Para este proyecto se conservan así para mantener claves legibles y reproducibles; las relaciones siguen usando la columna `*_key` de su propia dimensión.

## Granularidad

`FactNews` tiene granularidad de observación de noticia en el corte actual. `article_key` identifica la URL canónica y `observation_key` identifica esa noticia dentro de un `pipeline_run_id`; `FactNewsHistory.csv` conserva las observaciones de corridas anteriores para trazabilidad. `article_count` siempre vale 1 y permite calcular volumen con una medida estable. `InsightEvidence` tiene granularidad insight-artículo-run.

Los campos `risk_score`, sus componentes, `sentiment_score`, `semantic_score` y `extraction_completeness` son señales analiticas, no mediciones oficiales de impacto social ni probabilidades.
