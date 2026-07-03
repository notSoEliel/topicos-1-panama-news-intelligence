# Entorno y Variables

Fecha de referencia: 3 de julio de 2026.

## Requisitos

- Python 3.12 o superior.
- `uv`.
- Acceso a internet para auditoria y live scraping.
- `GROQ_API_KEY` para analisis principal con Groq.
- Ollama opcional para fallback local.

## Instalacion

```bash
uv sync
```

## Ejecucion de la app

```bash
uv run streamlit run main.py
```

## Variables de entorno

Crear `.env` desde `.env.example`:

```bash
GROQ_API_KEY=...
GROQ_MODEL=llama-3.1-8b-instant
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=gemma3:4b
```

## Comandos utiles

```bash
uv run python -m src.audit.run_source_audit
uv run python -m src.ingestion.run_scrapy
uv run python -m compileall src main.py
```

## Modos

- **Demo/offline:** carga `data/demo/noticias_demo.csv`; no hace scraping.
- **Live scraping:** ejecuta Scrapy con fuentes aprobadas, sitemaps auditados y limites de crawling.
