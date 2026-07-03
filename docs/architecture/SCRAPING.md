# Scraping Especifico

Referencia ampliada:

- [Flujo de scraping](../pipeline/scraping_flow.md)
- [Auditoria de fuentes](../sources/auditoria_fuentes.md)
- [Limitaciones y riesgos](SCRAPING_LIMITATIONS.md)

La seleccion final inicial usa Telemetro, La Prensa, Panama America, Mi Diario y Metro Libre. La decision sale de `docs/sources/auditoria_fuentes.md` y `data/audit/source_scores.csv`.

Cada spider parte de sitemaps auditados, filtra secciones validas y acepta solo patrones reales de articulo. RSS puede consultarse manualmente como referencia, pero no participa como fallback automatico del pipeline.

Los metadatos estructurados inspeccionados incluyen JSON-LD, Open Graph, canonical URL, `article:published_time`, meta description y schema.org `NewsArticle`/`Article`.
