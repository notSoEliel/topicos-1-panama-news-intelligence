# Arquitectura Semestral

> Arquitectura vigente: Streamlit orquesta la corrida; Snowflake almacena el
> paquete publicado; Power BI consume el esquema analítico. Demo y live son
> modos explícitos y no deben mezclarse.

## Lectura relacionada

- [Documento maestro empresarial](../enterprise/DOCUMENTACION_COMPLETA_SEMESTRAL.md)
- [Pipeline paso a paso](../pipeline/pipeline_step_by_step.md)
- [Scraping detallado](../pipeline/scraping_flow.md)
- [Analisis LLM](../pipeline/llm_analysis.md)
- [ML/NLP semantico](../pipeline/semantic_ml.md)

## Flujo

```mermaid
flowchart TD
  A["Auditoria de fuentes"] --> B["Seleccion justificada 3-5 medios"]
  B --> C["Scrapy: robots + sitemaps + patrones"]
  C --> D["Normalizacion"]
  D --> E{"Proveedor LLM"}
  E -->|Principal| F["Groq"]
  E -->|Fallback local| G["Ollama"]
  E -->|Ultimo recurso| H["Heuristicas explicables"]
  F --> I["NLP semantico TF-IDF"]
  G --> I
  H --> I
  I --> J["Dashboard Streamlit"]
  J --> K{"Gates de publicación"}
  K -->|Revisión| L["Borrador live + trace"]
  K -->|Publicable| M["archive_run + Snowflake"]
  M --> N["Power BI: snapshot actual + historial"]
```

## Decisiones

- La auditoria precede a los spiders. Cada medio queda documentado en `docs/sources/`.
- Scrapy es el motor principal de ingesta; no se usa RSS como fallback general.
- `data/demo/noticias_demo.csv` es modo demo/offline explicito y visible en UI.
- Groq es el proveedor principal de analisis LLM. Ollama es fallback local opcional y la heuristica conserva explicabilidad.
- El NLP semantico usa TF-IDF, similitud coseno y clustering con `scikit-learn` por ser ligero y defendible.

## No scraping agresivo

- 10 a 25 URLs por fuente durante demo.
- `ROBOTSTXT_OBEY = True`.
- `DOWNLOAD_DELAY = 1.0`.
- Un request concurrente por dominio.
- Timeout de 15 segundos y un retry.
- Cache HTTP local durante pruebas.
