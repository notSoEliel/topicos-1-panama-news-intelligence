# Reporte Power BI web

## Resumen Ejecutivo

- Tarjetas: Total Noticias, Fuentes Activas, Riesgo Promedio, Noticias Criticas, Tasa Sentimiento Negativo y Cobertura Potencialmente Similar.
- Barras: volumen por fuente y riesgo promedio por fuente.
- Serie temporal: noticias y riesgo por fecha.
- Tabla: alertas con fuente, categoria, criticidad, riesgo, resumen y URL.

## Fuentes y Cobertura

- Matriz fuente-categoria-sentimiento.
- Participacion de cada medio en el volumen.
- Riesgo y completitud de extraccion por fuente.
- Segmentadores de fuente, categoria y fecha.

## Temas y Machine Learning

- Distribucion de noticias por `DimCluster`.
- Riesgo promedio por cluster.
- Keywords representativas.
- Tarjetas con `selected_k`, silhouette score e inercia desde `MLModelMetrics`.
- Tabla de coberturas potencialmente similares.

## Alertas y Noticias

- Tabla detallada de `FactNews`.
- Filtros por criticidad, sentimiento, riesgo y medio.
- Enlaces a los articulos originales.
- Resumen, razon del analisis y metodo utilizado.

## Calidad y Trazabilidad

- Modo del snapshot: demo/offline o live scraping.
- Fecha del corte.
- Estado de fuentes y score de auditoria.
- Completitud de campos.
- Distribucion de Groq, Ollama y heuristica.

## Publicacion verificada

La publicacion web fue verificada en el workspace institucional `Semestral Topicos 1` el 2026-07-10.

- Modelo semantico: `Panama News Intelligence Model`.
- Informe: `Panama News Intelligence Semestral`.
- Enlace del informe: `https://app.powerbi.com/groups/63bc986a-c749-4e61-810b-9651793a90a9/reports/666d8dee-2d7a-4967-9143-e79979823f77?experience=power-bi`.
- Enlace del modelo: `https://app.powerbi.com/groups/63bc986a-c749-4e61-810b-9651793a90a9/datasets/aec495c7-696e-4f34-aee4-7b5c75c617dd/details?experience=power-bi`.
- Paginas creadas: `Resumen Ejecutivo`, `Temas y Clusters`, `Modelo ML`, `Riesgo Ejecutivo`, `Alertas Criticas` y `Fuentes y Cobertura`.
- El modelo contiene `FactNews`, las dimensiones del modelo estrella, `MLModelMetrics` y `SnapshotInfo`.
- El informe contiene una tabla de noticias, un grafico de distribucion por cluster, una tarjeta de silhouette score, una tarjeta de riesgo promedio, una tabla de alertas y un grafico de cobertura por fuente.

La vista de modelo de Power BI mostro relaciones automaticas para `FactNews-DimCluster`, `FactNews-DimDate`, `FactNews-DimSource` y `DimCluster-MLModelMetrics`. El tenant dejo el modelo en modo de visualizacion, por lo que las relaciones restantes (`category_key`, `sentiment_key`, `criticality_key` y `analysis_method_key`) deben revisarse manualmente si la cuenta habilita edicion web del modelo.
