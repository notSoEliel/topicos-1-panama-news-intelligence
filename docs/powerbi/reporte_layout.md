# Layout final del informe Power BI

El informe conserva los seis requisitos del examen: ML, justificación y resultados, modelo estrella, dashboards interactivos, KPIs y evidencia del LLM. La primera página resume; las páginas restantes contienen el detalle técnico y operativo.

## Filtro ejecutivo común

En `Resumen ejecutivo`, `Riesgo y alertas` y `Temas y clusters` aplicar:

```text
DimRun[is_latest_published] = TRUE()
```

Los segmentadores de fuente, categoría, sentimiento, prioridad y fecha deben permanecer sincronizados con esos filtros. `Cobertura y trazabilidad` puede consultar el historial completo.

## Página 1 — Resumen ejecutivo

Objetivo: responder qué se capturó, qué riesgo concentra la cobertura y cuál es el estado del corte.

- Encabezado con `generated_at`, modo (`live scraping`) y `pipeline_run_id`.
- KPIs: noticias, fuentes, riesgo promedio, alertas P1/P2, revisión humana y fuentes desactualizadas.
- Línea de noticias por fecha y barras de riesgo promedio por fuente.
- Dona o barras de criticidad/prioridad.
- Matriz fuente → categoría → sentimiento.
- Tarjeta o tabla breve de `LLMInsights` con resumen, tema/riesgo dominante, proveedor y conteo de evidencia.

## Página 2 — Riesgo y alertas

Objetivo: priorizar revisión humana.

- KPIs de P1, P2, alto riesgo y negativas.
- Barras de alertas por fuente y prioridad.
- Tabla de alertas con fecha Panamá, fuente, categoría, sentimiento, criticidad, prioridad, riesgo, titular, resumen, `analysis_reason`, `analysis_method` y URL.
- Formato condicional amber/rose para prioridad y riesgo.
- Segmentadores de prioridad, criticidad, fuente, categoría y fecha.

## Página 3 — Temas y clusters

Objetivo: mostrar la técnica no supervisada y sus resultados sin ocultar sus limitaciones.

- Barras de volumen por `cluster_label`.
- Riesgo promedio por cluster.
- Tabla de keywords, volumen, riesgo promedio y calidad.
- Visual de distribución por categoría/sentimiento al seleccionar un cluster.
- Nota visible: “K-Means se eligió para descubrir agrupaciones temáticas sin etiquetas iniciales; el resultado actual es exploratorio y requiere revisión humana porque el silhouette está bajo el umbral”.

## Página 4 — Calidad del modelo ML

Objetivo: justificar el modelo y explicar sus resultados.

- Tarjetas: algoritmo, `selected_k`, silhouette, inercia, número de features y tamaño de muestra.
- Tabla de candidatos `candidate_diagnostics` si está disponible.
- Tabla `MLModelMetrics` y `DimCluster` con `meets_quality_gate`, `is_experimental` y umbral.
- Texto explicativo: clustering no supervisado, criterio de K, interpretación de cohesión/separación y limitaciones.

## Página 5 — Evidencia LLM

Objetivo: hacer auditable el uso del modelo de lenguaje.

- Tabla de insights: titular, resumen ejecutivo, proveedor, fecha, `pipeline_run_id` y `evidence_count`.
- Tabla puente `InsightEvidence` relacionada con `FactNews` para navegar del insight a los artículos.
- Tabla de artículos de evidencia con titular, fuente, categoría, riesgo, fecha Panamá y URL.
- Indicadores de cobertura de evidencia y método (`groq`, `ollama`, `heuristic_fallback`).
- Nota: el LLM apoya el análisis; no sustituye la revisión humana.

## Página 6 — Cobertura y trazabilidad

Objetivo: demostrar reproducibilidad e historial.

- Tabla/matriz de `DimRun`, estado, modo, fecha, `pipeline_run_id`, filas y `is_latest_published`.
- Cobertura por fuente: artículos, `freshness_hours`, robots, sitemap, score y recomendación.
- Completitud de extracción, duplicados potenciales y distribución de métodos.
- Tabla de relaciones clave y `SnapshotInfo`.
- Indicador visible: el snapshot ejecutivo es `live scraping`; `demo/offline` solo es una ejecución local explícita y no se publica.

## Criterio visual de aceptación

Cada página debe tener al menos cuatro visuales legibles, un objetivo analítico claro, segmentadores pertinentes y dos interacciones comprobadas: selección cruzada entre visuales y navegación/filtrado hacia el detalle. No se aceptan visuales vacíos, títulos automáticos sin contexto ni grandes zonas sin contenido.
