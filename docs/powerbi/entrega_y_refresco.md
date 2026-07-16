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

## Actualizar Power BI web

Regenerar el archivo local no cambia automaticamente un modelo que ya fue importado en Power BI web. Despues de regenerar:

1. Cargar el nuevo `panama_news_powerbi.xlsx` en el workspace, o reemplazar/refrescar el origen del modelo existente.
2. Confirmar que aparezcan `LLMInsights`, `DimRun` y `FactSourceRun`, y que `FactNews` incluya `critical_alert_value`, `negative_sentiment_value`, `analysis_provider`, `alert_priority` y `observation_key`.
3. Aplicar las medidas de `medidas.dax`.
4. Revisar las interacciones y visuales usando `reporte_layout.md`.

Si el reporte sigue mostrando solamente columnas antiguas como `Heuristica`, se esta viendo el modelo importado anterior, no el snapshot actual.

## Criterio de evidencia

La fecha y el modo del corte se verifican en `SnapshotInfo.csv`, el proveedor por noticia en `FactNews.csv` y la lectura ejecutiva en `LLMInsights.csv`. No se debe presentar un resultado offline como si fuera una corrida live.
