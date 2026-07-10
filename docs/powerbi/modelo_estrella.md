# Modelo estrella

La tabla central es `FactNews`: una fila representa una noticia aceptada por el spider y analizada por el pipeline.

```mermaid
flowchart TD
  F[FactNews] --> D1[DimDate]
  F --> D2[DimSource]
  F --> D3[DimCategory]
  F --> D4[DimSentiment]
  F --> D5[DimCriticality]
  F --> D6[DimCluster]
  F --> D7[DimAnalysisMethod]
```

Relaciones, todas de uno a muchos desde la dimension hacia la fact:

- `DimDate[date_key]` -> `FactNews[date_key]`
- `DimSource[source_key]` -> `FactNews[source_key]`
- `DimCategory[category_key]` -> `FactNews[category_key]`
- `DimSentiment[sentiment_key]` -> `FactNews[sentiment_key]`
- `DimCriticality[criticality_key]` -> `FactNews[criticality_key]`
- `DimCluster[cluster_key]` -> `FactNews[cluster_key]`
- `DimAnalysisMethod[analysis_method_key]` -> `FactNews[analysis_method_key]`

No se conectan `MLModelMetrics` ni `SnapshotInfo` al modelo principal. Son tablas de contexto para mostrar la calidad del modelo y el origen del corte sin crear rutas ambiguas.

## Granularidad

`FactNews` tiene granularidad de noticia. `article_count` siempre vale 1 y permite calcular volumen con una medida estable.

Los campos `risk_score`, `sentiment_score`, `semantic_score` y `extraction_completeness` son señales analiticas, no mediciones oficiales de impacto social ni probabilidades.
