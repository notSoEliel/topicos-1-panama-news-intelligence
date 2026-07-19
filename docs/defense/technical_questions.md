# Preguntas Tecnicas Probables

Fecha de referencia: 18 de julio de 2026.

## Que pasa si Groq falla?

El sistema intenta Ollama si esta habilitado. Si tambien falla, usa heuristicas locales explicables.

## Como evitan que el LLM devuelva basura?

Se usa schema JSON, temperatura 0, `response_format` en Groq y validacion posterior en `_merge_analysis`.

## Por que el dataset offline no es trampa?

Porque se muestra explicitamente como modo demo/offline. No reemplaza fallas del scraping vivo en silencio.

## Como se seleccionaron fuentes?

Mediante auditoria documentada: robots, sitemaps, patrones de URL, secciones, metadatos, campos extraibles y riesgos.

## Que parte es ML?

La capa semantica con TF-IDF, similitud coseno y KMeans. Convierte texto a vectores, agrupa noticias y detecta similares.

## Que limitaciones existen?

Los sitios pueden cambiar HTML, sitemaps o robots. El LLM puede fallar o variar. TF-IDF depende del texto disponible y no entiende contexto profundo como un modelo generativo.
