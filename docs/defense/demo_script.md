# Guion de Presentacion 5-7 Minutos

Fecha de referencia: 18 de julio de 2026.

## 0:00 - 0:45 Apertura

Presento Panama News Intelligence Semestral, un proyecto academico aplicado para monitorear noticias panamenas usando scraping especifico, analisis con LLM y NLP semantico.

## 0:45 - 1:30 Problema

Los medios publican informacion dispersa. Para entender tendencias, riesgos y cobertura, se necesita un pipeline que recopile noticias, las estructure, las analice y las presente en un dashboard.

## 1:30 - 2:20 Auditoria de fuentes

Antes de scrapear, el proyecto audita medios panamenos. Revisa robots.txt, sitemaps, patrones de articulos, secciones, metadatos y riesgos. La evidencia queda en `docs/sources/` y `data/audit/`.

## 2:20 - 3:10 Scraping especifico

La ingesta usa Scrapy. Cada fuente aprobada tiene sitemap, secciones, patrones y selectores. El sistema respeta robots, delays, cache y limites. No usa RSS como fallback automatico.

## 3:10 - 4:10 Analisis LLM

Groq es el proveedor principal. El prompt exige JSON con categoria, sentimiento, criticidad, riesgo, temas y razon. Si Groq falla, entra Ollama; si tambien falla, heuristicas locales explicables.

## 4:10 - 5:10 ML/NLP semantico

Despues del LLM, el proyecto aplica TF-IDF, similitud coseno y KMeans. Se prueba k entre 2 y 5 y se escoge el mayor silhouette score. Esto agrupa noticias, genera keywords, detecta temas emergentes y marca posibles duplicados o cobertura similar.

## 5:10 - 6:20 Dashboard y asistente

Muestro la pantalla previa, ejecucion manual, progreso real, metricas, resumen, clusters, alertas, noticias individuales, asistente de datos, estado por fuente y trace log. Luego muestro el workbook del modelo estrella y las paginas del reporte en Power BI web.

## 6:20 - 7:00 Cierre y limitaciones

El sistema es defendible porque combina datos vivos, modo demo/offline explicito, modelo estrella, KPIs observables, trazabilidad y explicabilidad. Las limitaciones principales son cambios en sitios web, dependencia opcional de la clave Groq, snapshot manual de Power BI y agrupaciones semanticas aproximadas.
