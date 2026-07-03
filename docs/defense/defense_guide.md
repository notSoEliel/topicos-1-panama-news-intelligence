# Guia de Defensa

Fecha de referencia: 3 de julio de 2026.

## Tesis del proyecto

El proyecto demuestra un sistema aplicado de ingenieria de datos e inteligencia artificial para monitorear noticias panamenas mediante scraping responsable, analisis LLM y NLP semantico.

## Puntos clave

- La seleccion de fuentes no fue arbitraria: se auditaron robots, sitemaps, patrones y metadatos.
- Scrapy se usa como motor profesional, no scraping improvisado.
- Groq aporta analisis semantico; Ollama y heuristicas aseguran continuidad.
- TF-IDF, similitud coseno y KMeans agregan ML defendible y explicable.
- El modo demo/offline es transparente y no oculta fallas.
- El dashboard esta disenado para monitoreo ejecutivo.

## Como defender decisiones

- **Por que Scrapy:** respeta robots, maneja crawling, cache y limites.
- **Por que Groq:** proveedor rapido y estructurado para clasificacion.
- **Por que heuristicas:** resiliencia y explicabilidad.
- **Por que TF-IDF/KMeans:** suficiente para dataset pequeno, explicable y reproducible.
- **Por que no RSS fallback:** el objetivo es scraping especifico basado en sitemaps y patrones auditados.
