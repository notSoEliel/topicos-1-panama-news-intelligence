# Entrega y refresco de Power BI

## Que se entrega

El entregable reproducible es `data/powerbi/panama_news_powerbi.xlsx`. Contiene:

- `FactNews`: una fila por noticia, con fuente, categoria, sentimiento, riesgo, alerta y proveedor de analisis.
- `FactNewsHistory.csv`: histórico completo de observaciones, separado del workbook para auditoría y comparación.
- `DimDate`, `DimSource`, `DimCategory`, `DimSentiment`, `DimCriticality`, `DimCluster` y `DimAnalysisMethod`.
- `MLModelMetrics`: evidencia del clustering TF-IDF + K-Means y su silhouette score.
- `LLMInsights`: resumen ejecutivo, tema principal, fuente de mayor riesgo y alertas generadas por LLM.
- `SnapshotInfo`: fecha, modo de ejecucion, fuentes y limite del corte.
- `DimRun`: historial de corridas publicadas y corrida actual.
- `FactSourceRun`: frescura, articulos extraidos y estado de cada fuente por corrida.

El archivo es un snapshot de una corrida. Power BI no ejecuta Scrapy ni Ollama por si solo.

## Regenerar el snapshot

Desde la raiz del proyecto:

```bash
./scripts/regenerate_snapshot.sh 10
```

El `10` significa hasta 10 articulos por fuente durante la demo. El orden de analisis es:

1. Groq, si existe `GROQ_API_KEY`.
2. Ollama local, si esta disponible.
3. Heuristica local explicable, solamente si los LLM fallan.

La corrida respeta robots.txt, usa cache, espera entre solicitudes, limita retries y deja trazabilidad en `data/analysis/`.

## Actualizar Power BI web desde Snowflake

La integración Snowflake actual publica primero en Snowflake. Después de una nueva corrida:

1. Ejecutar la publicación desde Streamlit o `publish_run_to_snowflake`.
2. En Power BI, refrescar el modelo Snowflake `SNOWFLAKE_LEARNING_DB.PANAMA_NEWS`.
3. Confirmar que aparezcan `LLMInsights`, `DimRun` y `FactSourceRun`, y que
   `FactNews` incluya los campos canónicos `has_priority_alert`,
   `requires_human_review`, `analysis_method`, `alert_priority`,
   `risk_contract_version`, `score_scale` y `observation_key`. No esperar los
   aliases históricos `critical_alert_value`, `negative_sentiment_value` o
   `analysis_provider`.
4. Aplicar las medidas de `medidas.dax`.
5. Revisar las interacciones y visuales usando `reporte_layout.md`.

El workbook local solo se usa como respaldo cuando se necesita una importación basada en archivo.

Si el reporte sigue mostrando solamente columnas antiguas como `Heuristica`, se esta viendo el modelo importado anterior, no el snapshot actual.

## Criterio de evidencia

La fecha y el modo del corte se verifican en `SnapshotInfo.csv`, el proveedor por noticia en `FactNews.csv` y la lectura ejecutiva en `LLMInsights.csv`. No se debe presentar un resultado offline como si fuera una corrida live.
