# Secciones del Dashboard

Fecha de referencia: 18 de julio de 2026.

## Metricas superiores

- **Noticias:** cantidad de noticias tras filtros.
- **Fuentes:** medios activos.
- **Riesgo promedio:** promedio de `risk_score`.
- **Alertas:** noticias con criticidad alta o riesgo elevado.
- **Sentimiento negativo:** porcentaje de noticias con tono negativo.
- **Alto riesgo:** cantidad de noticias con `risk_score >= 60`.
- **Cobertura similar:** posibles coberturas repetidas segun `semantic_score`.
- **Completitud extraccion:** presencia de titulo, fecha, canonical, descripcion y texto.

## Resumen

Incluye riesgo por fuente, temas emergentes y matriz fuente-categoria-sentimiento.

## Clusters

Muestra agrupaciones tematicas generadas por TF-IDF y KMeans. Sirve para explicar tendencias y cobertura similar.

## Alertas

Lista noticias de mayor riesgo con razon de alerta y enlace.

## Noticias

Permite seleccionar una noticia individual, ver resumen, explicacion del analisis, metodo usado, cluster y keywords.

## Asistente de datos

Permite preguntar sobre el dataset filtrado en lenguaje natural. Groq propone un plan JSON limitado a dimensiones, metricas y terminos autorizados; Ollama es el fallback local para planificar o redactar consultas numéricas; Pandas calcula el resultado y la interfaz muestra la evidencia utilizada. Las preguntas sobre personas, lugares o hechos se resuelven mediante búsqueda grounded: si solo existe una mención, se muestra el extracto sin afirmar que la entidad sea el sujeto principal. Si no hay coincidencias, el asistente lo informa en vez de devolver un conteo genérico.

## Estado fuentes

Tabla de conteo, riesgo promedio y alertas por fuente. Tambien muestra metodo de extraccion y analisis por noticia.

## Historial

Muestra corridas live publicadas, `pipeline_run_id`, modo, fecha, filas y el
indicador `is_latest_published`. El histórico de observaciones no debe mezclarse
con `FactNews` al calcular KPIs del corte actual.

## Trace Log

Registro de ejecucion. Permite defender que el modo demo/offline, scraping, analisis y NLP ocurrieron de forma trazable.
