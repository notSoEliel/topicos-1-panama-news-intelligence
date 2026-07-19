# Guia de Defensa

Fecha de referencia: 18 de julio de 2026.

## Tesis del proyecto

El proyecto demuestra un sistema aplicado de ingenieria de datos e inteligencia artificial para monitorear noticias panamenas mediante scraping responsable, analisis LLM y NLP semantico.

## Puntos clave

- La seleccion de fuentes no fue arbitraria: se auditaron robots, sitemaps, patrones y metadatos.
- Scrapy se usa como motor profesional, no scraping improvisado.
- Groq aporta analisis semantico; Ollama y heuristicas aseguran continuidad.
- TF-IDF, similitud coseno y KMeans agregan ML defendible y explicable.
- El valor de `k` se selecciona mediante silhouette score y queda exportado como evidencia.
- El modelo estrella separa `FactNews` de dimensiones de fecha, fuente, categoria, sentimiento, criticidad, cluster y metodo.
- Power BI web consume el mismo snapshot que Streamlit mediante un workbook reproducible.
- El asistente de datos usa Groq para planificar preguntas, Ollama como fallback local y Pandas para calcular resultados verificables; las preguntas sobre entidades activan una búsqueda grounded que no convierte una mención textual en una afirmación causal.
- El modo demo/offline es transparente y no oculta fallas.
- El dashboard esta disenado para monitoreo ejecutivo.

## Como defender decisiones

- **Por que Scrapy:** respeta robots, maneja crawling, cache y limites.
- **Por que Groq:** proveedor rapido y estructurado para clasificacion.
- **Por que heuristicas:** resiliencia y explicabilidad.
- **Por que TF-IDF/KMeans:** suficiente para dataset pequeno, explicable y reproducible.
- **Por que no RSS fallback:** el objetivo es scraping especifico basado en sitemaps y patrones auditados.
- **Por que estos KPIs:** volumen, riesgo, criticidad, sentimiento, cobertura similar y completitud son observables con los campos extraidos; no se inventan metricas de audiencia o viralidad.
- **Como se evita la alucinacion del asistente:** el LLM no ejecuta codigo; produce un plan con campos permitidos y la respuesta se basa en una agregacion local.
