# Entorno y Variables

Fecha de referencia: 18 de julio de 2026.

## Requisitos

- Python 3.12 o superior.
- `uv`.
- Acceso a internet para auditoria y live scraping.
- `GROQ_API_KEY` opcional para análisis principal con Groq.
- Ollama opcional para fallback local.
- Credenciales Snowflake si se quiere publicar o ejecutar el healthcheck.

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
SNOWFLAKE_ACCOUNT=
SNOWFLAKE_USER=
SNOWFLAKE_WAREHOUSE=
SNOWFLAKE_DATABASE=
SNOWFLAKE_SCHEMA=PANAMA_NEWS
SNOWFLAKE_ROLE=
SNOWFLAKE_AUTHENTICATOR=externalbrowser
SNOWFLAKE_PASSWORD=
```

## Comandos utiles

```bash
uv run python -m src.audit.run_source_audit
uv run python -m src.ingestion.run_scrapy
uv run python -m compileall src main.py
uv run python scripts/snowflake_healthcheck.py
```

## Modos

- **Demo/offline:** carga `data/demo/noticias_demo.csv`; no hace scraping.
- **Live scraping:** ejecuta Scrapy con fuentes aprobadas, sitemaps auditados y limites de crawling.

## Publicación

Una corrida live válida se archiva en `data/runs/<run_id>/`, genera el paquete
Power BI local y puede publicarse desde Streamlit con **Publicar snapshot Power
BI**. El destino principal es `SNOWFLAKE_DATABASE.PANAMA_NEWS`; el workbook
local se conserva como respaldo.

El modo `demo/offline` es exclusivamente local y las funciones de publicación
lo rechazan para evitar contaminar el historial.
