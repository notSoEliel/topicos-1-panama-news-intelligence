# Secciones del Dashboard

Fecha de referencia: 3 de julio de 2026.

## Metricas superiores

- **Noticias:** cantidad de noticias tras filtros.
- **Fuentes:** medios activos.
- **Riesgo promedio:** promedio de `risk_score`.
- **Alertas:** noticias con criticidad alta o riesgo elevado.
- **Duplicadas/similares:** posibles coberturas repetidas segun `semantic_score`.

## Resumen

Incluye riesgo por fuente, temas emergentes y matriz fuente-categoria-sentimiento.

## Clusters

Muestra agrupaciones tematicas generadas por TF-IDF y KMeans. Sirve para explicar tendencias y cobertura similar.

## Alertas

Lista noticias de mayor riesgo con razon de alerta y enlace.

## Noticias

Permite seleccionar una noticia individual, ver resumen, explicacion del analisis, metodo usado, cluster y keywords.

## Estado fuentes

Tabla de conteo, riesgo promedio y alertas por fuente. Tambien muestra metodo de extraccion y analisis por noticia.

## Trace Log

Registro de ejecucion. Permite defender que el modo demo/offline, scraping, analisis y NLP ocurrieron de forma trazable.
