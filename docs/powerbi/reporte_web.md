# Reporte Power BI web

## Objetivo del informe

El informe debe permitir responder en una sola sesión: cuánto se capturó, qué fuentes concentran riesgo, qué categorías/sentimientos dominan, qué alertas exigen revisión y qué lectura aporta el LLM. Cada página debe ocupar el canvas con visuales legibles; una tabla pequeña aislada no cumple este objetivo.

## Resumen Ejecutivo

- Tarjetas: Total Noticias, Fuentes Activas, Riesgo Promedio, Alertas P1/P2, Tasa Sentimiento Negativo y Cobertura Potencialmente Similar.
- Barras: volumen por fuente y riesgo promedio por fuente.
- Serie temporal: noticias y riesgo por fecha.
- Tabla: alertas con fuente, categoria, criticidad, riesgo, resumen y URL.
- Bloque de texto o tabla `LLMInsights` con `headline`, `executive_summary`, proveedor y preguntas sugeridas.

## Fuentes y Cobertura

- Matriz fuente-categoria-sentimiento.
- Participacion de cada medio en el volumen.
- Riesgo y completitud de extraccion por fuente.
- Frescura y fuentes desactualizadas desde `FactSourceRun`.
- Segmentadores de fuente, categoria y fecha.

## Temas y Machine Learning

- Distribucion de noticias por `DimCluster`.
- Riesgo promedio por cluster.
- Keywords representativas.
- Tarjetas con `selected_k`, silhouette score e inercia desde `MLModelMetrics`.
- Etiqueta de calidad del clustering para contextualizar el silhouette.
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
- Evidencia de artículos usados por el insight LLM mediante `evidence_article_keys`.
- `Run ID`, modo demo/live y estado de publicación.
- Indicador visible de modo (`live scraping` o `demo/offline`) y fecha del snapshot.

## Estado de publicación

La publicación inicial del modelo anterior fue verificada en el workspace institucional `Semestral Topicos 1` el 2026-07-10. En la rama `snowflake-integracion`, el origen objetivo es el esquema `SNOWFLAKE_LEARNING_DB.PANAMA_NEWS`; el workbook actual queda como artefacto de respaldo.

- Modelo semantico: `Panama News Intelligence Model`.
- Informe: `Panama News Intelligence Semestral`.
- Enlace del informe: `https://app.powerbi.com/groups/63bc986a-c749-4e61-810b-9651793a90a9/reports/666d8dee-2d7a-4967-9143-e79979823f77?experience=power-bi`.
- Enlace del modelo: `https://app.powerbi.com/groups/63bc986a-c749-4e61-810b-9651793a90a9/datasets/aec495c7-696e-4f34-aee4-7b5c75c617dd/details?experience=power-bi`.
- Paginas creadas: `Resumen Ejecutivo`, `Temas y Clusters`, `Modelo ML`, `Riesgo Ejecutivo`, `Alertas Criticas` y `Fuentes y Cobertura`.
- El modelo actual contiene `FactNews`, las dimensiones del modelo estrella, `DimRun`, `FactSourceRun`, `MLModelMetrics`, `SnapshotInfo` y `LLMInsights`.
- La versión inicial contenía una tabla de noticias, un gráfico de distribución por cluster, una tarjeta de silhouette score, una tarjeta de riesgo promedio, una tabla de alertas y un gráfico de cobertura por fuente. Esa composición era funcional pero visualmente insuficiente; el layout objetivo está en `reporte_layout.md` y todavía debe aplicarse al informe web.

Las relaciones propuestas están verificadas en el manifiesto local y en `modelo_estrella.md`; deben revisarse en la vista de modelo después de importar el workbook actual. `LLMInsights`, `MLModelMetrics` y `SnapshotInfo` son tablas de contexto y no deben crear rutas ambiguas en el modelo.
