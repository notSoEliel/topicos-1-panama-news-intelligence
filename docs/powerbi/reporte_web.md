# Especificación funcional del informe Power BI

El informe final se construye sobre el modelo estrella publicado en `SNOWFLAKE_LEARNING_DB.PANAMA_NEWS`. Debe conservar los resultados de K-Means, las métricas y justificación ML, los KPIs, las seis páginas y la evidencia LLM. El detalle visual está en `reporte_layout.md`.

## Modelo y origen

- Origen: Snowflake, modo **Import** para esta etapa.
- Tablas: `FactNews`, `DimDate`, `DimSource`, `DimCategory`, `DimSentiment`, `DimCriticality`, `DimAlertPriority`, `DimCluster`, `DimAnalysisMethod`, `DimRun`, `FactSourceRun`, `MLModelMetrics`, `SnapshotInfo`, `LLMInsights` e `InsightEvidence`.
- El filtro ejecutivo es `DimRun[is_latest_published] = TRUE()`.
- Las relaciones son 1:* desde dimensiones hacia hechos y unidireccionales; la tabla puente conecta `LLMInsights` con `InsightEvidence` y esta con `FactNews`.
- El workbook `data/powerbi/panama_news_powerbi.xlsx` es respaldo reproducible; Snowflake es el origen publicado.

## Páginas obligatorias

1. Resumen ejecutivo.
2. Riesgo y alertas.
3. Temas y clusters.
4. Calidad del modelo ML.
5. Evidencia LLM.
6. Cobertura y trazabilidad.

Cada página debe cumplir el criterio de cuatro visuales, filtros pertinentes y dos interacciones verificadas. La calidad baja del clustering se presenta explícitamente como resultado experimental, no se elimina.

## Actualización

La aplicación local ejecuta Scrapy, análisis ML/LLM y publica un snapshot validado en Snowflake. Power BI no ejecuta Scrapy ni el LLM: al pulsar **Actualizar datos**, vuelve a consultar Snowflake y carga los datos publicados. El refresh no crea una corrida nueva; la corrida se crea cuando se ejecuta y publica el pipeline.

Antes de actualizar:

```bash
uv run python scripts/validate_deliverable.py
```

Después de actualizar, comprobar filas, tipos, `pipeline_run_id`, `is_latest_published`, relaciones y capturas de las seis páginas.
