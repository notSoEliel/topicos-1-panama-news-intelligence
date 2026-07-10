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
