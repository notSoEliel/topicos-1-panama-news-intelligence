# Limitaciones y Riesgos

Fecha de referencia: 18 de julio de 2026.

## Scraping

- HTML y sitemaps pueden cambiar.
- Algunas fuentes mezclan secciones de distinto valor para monitoreo ejecutivo.
- El contenido puede traer articulos antiguos si el sitemap no ordena como se espera.

## LLM

- Groq requiere clave.
- Ollama requiere servicio local.
- Un LLM puede producir salidas incorrectas; por eso se valida y se conserva fallback.

## Heuristicas

- Son interpretables, pero limitadas.
- Dependen de palabras clave.
- No sustituyen comprension completa de contexto.

## ML/NLP

- TF-IDF detecta similitud lexical, no significado profundo.
- KMeans puede agrupar de forma imperfecta con pocos datos.
- `semantic_score` es senal exploratoria, no prueba definitiva de duplicidad.

## Operacion

- Live scraping depende de internet.
- Modo demo/offline depende de un CSV curado.
- El proyecto prioriza defensa academica y trazabilidad sobre infraestructura productiva.
