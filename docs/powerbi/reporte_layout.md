# Layout objetivo del dashboard

Este es el criterio de aceptación visual para Power BI web. El canvas no debe dejar la mayor parte del espacio vacío.

## Página 1: Resumen Ejecutivo

Filtro de página obligatorio: `DimRun[is_latest_published] = TRUE()`. El historial se conserva para la página de trazabilidad y comparaciones, pero los KPIs ejecutivos deben representar un solo corte.

Fila superior: tarjetas `Total Noticias`, `Fuentes Activas`, `Riesgo Promedio`, `Noticias Críticas`, `Tasa Sentimiento Negativo` y `Proveedor LLM del corte`.

Fila central izquierda: columnas de riesgo promedio por `DimSource[source]`. Fila central derecha: dona o columnas de noticias por `DimCriticality[criticality]`.

Fila inferior izquierda: serie temporal de noticias por `DimDate[date]`. Fila inferior derecha: matriz o treemap de `source -> category -> sentiment`.

Debajo o en una franja lateral: `LLMInsights[executive_summary]`, `top_risk_source`, `top_topic` y las tres preguntas sugeridas. Debe mostrar también `SnapshotInfo[snapshot_mode]` y `SnapshotInfo[generated_at]`.

Interacciones obligatorias: segmentadores de fuente, categoría, sentimiento y fecha; selección cruzada entre gráfico de fuentes, criticidad y tabla de alertas.

## Página 2: Alertas y Noticias

Tarjetas para críticas, alto riesgo y negativas. Tabla ancha con título, fuente, categoría, criticidad, riesgo, resumen, `analysis_reason`, `analysis_method` y URL. Aplicar formato condicional amber/rose a criticidad y riesgo.

## Página 3: Temas y Clusters

Dispersión de clusters con tamaño por noticias y color por cluster; barras de temas emergentes; tabla de keywords, volumen, riesgo promedio y silhouette. El usuario debe poder seleccionar un cluster y filtrar la tabla.

## Página 4: Cobertura y Fuentes

Matriz fuente-categoría-sentimiento; barras de artículos por fuente; tabla de estado de auditoría con score, robots, sitemap, recomendación y artículos del snapshot.

## Página 5: Modelo ML y calidad

Tarjetas para algoritmo, `selected_k`, silhouette, número de features y tamaño de muestra. Gráfico comparativo de clusters y tabla de `MLModelMetrics`/`DimCluster`. Explicar en un tooltip que clustering es no supervisado y que silhouette evalúa separación/cohesión.

## Página 6: Trazabilidad

Tabla o matriz de `SnapshotInfo`, distribución de `analysis_method_key`, completitud de extracción, duplicados potenciales y método de extracción. Incluir una nota visible: `demo/offline` es una ejecución local explícita; no es un fallback silencioso.

## Criterio de entrega

Una página se considera terminada cuando tiene al menos cuatro visuales legibles, dos interacciones verificables y un objetivo analítico claro. Las medidas DAX se toman de `docs/powerbi/medidas.dax`; el paquete actual incluye `LLMInsights.csv` para que el requisito de LLM sea visible en el modelo y no quede solo en código.
