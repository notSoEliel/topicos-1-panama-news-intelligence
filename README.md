# Panama News Intelligence Semestral

Sistema academico para auditar fuentes de noticias panamenas, extraer articulos con spiders especificos, analizarlos con Groq/Ollama/heuristicas y presentar monitoreo ejecutivo con NLP semantico en Streamlit.

## Documentacion

- [Documento maestro empresarial](docs/enterprise/DOCUMENTACION_COMPLETA_SEMESTRAL.md)
- [Referencia tecnica](docs/reference/file_inventory.md)
- [Pipeline paso a paso](docs/pipeline/pipeline_step_by_step.md)
- [Guia de usuario](docs/user_guide/user_manual.md)
- [Guia de defensa](docs/defense/defense_guide.md)
- [Guion de demo 5-7 minutos](docs/defense/demo_script.md)

## Ejecucion rapida

```bash
uv sync
uv run python -m src.audit.run_source_audit
uv run streamlit run main.py
```

Al abrir la app no se ejecuta el pipeline automaticamente. Primero aparece una pantalla de preparacion para escoger modo, fuentes, limite por fuente y proveedores de analisis; el pipeline corre solo al presionar **Ejecutar monitoreo**. Durante la ejecucion, la app muestra un estado progresivo con la fase real: carga demo o Scrapy, analisis por noticia y NLP semantico.

## Fuentes seleccionadas

La seleccion no esta fija por herencia del proyecto anterior. Primero se ejecuta una auditoria sobre medios panamenos y se guarda evidencia en:

- `docs/sources/auditoria_fuentes.md`
- `docs/sources/{medio}.md`
- `data/audit/source_scores.csv`
- `data/audit/sitemap_samples/`

La auditoria recomienda Telemetro, La Prensa, Panama America, Mi Diario y Metro Libre por cobertura y estabilidad observadas. El Siglo, TVN, En Segundos y La Estrella quedan documentados como evaluados o reserva; la selección es justificable y revisable, no automática.

Las limitaciones conocidas del scraping estan documentadas en `docs/architecture/SCRAPING_LIMITATIONS.md`.

## Scraping

La ingesta usa Scrapy como motor principal:

- `robots.txt` obligatorio.
- Descubrimiento por sitemaps auditados.
- Patrones reales de URL de articulos.
- Spiders especificos por fuente.
- Maximo 10 a 25 URLs por fuente durante demo.
- Delays, timeouts, retries limitados y user-agent identificable.

RSS no es fallback automatico. El dataset local solo se usa cuando el usuario activa modo demo/offline transparente.

## Pruebas basicas

```bash
uv run python -m pytest -q
uv run python -m compileall src main.py
uv run python -m src.audit.run_source_audit
uv run python -m src.ingestion.run_scrapy
uv run python scripts/validate_deliverable.py
```

`pytest` pertenece al grupo de dependencias de desarrollo y se instala con `uv sync --dev`.

## Variables

Copia `.env.example` a `.env` si usaras Groq u Ollama:

```bash
GROQ_API_KEY=...
GROQ_MODEL=llama-3.1-8b-instant
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=gemma3:4b
```

El modo demo/offline es explicito: no oculta errores del scraping vivo.

Si `GROQ_API_KEY` no está configurada, la aplicación intenta Ollama local antes de llegar a la heurística. La heurística solo aparece como último fallback explicable y cada noticia conserva el método real utilizado. El snapshot live actual fue regenerado con `ollama:gemma3:4b`.

## Power BI

Streamlit es el centro operativo: una ejecución prepara un borrador, valida gates y publica el historial al pulsar **Publicar snapshot Power BI**. En la rama `snowflake-integracion`, Snowflake es el destino principal y `data/powerbi/` queda como respaldo reproducible. Cada corrida queda archivada en `data/runs/<run_id>/` con artículos, cobertura, métricas, insight, trace y manifest.

Power BI debe conectarse directamente al esquema Snowflake `PANAMA_NEWS`, que incluye la historia publicada, `DimRun` y `FactSourceRun`. El modelo estrella, las medidas DAX y el layout visual del reporte están documentados en `docs/powerbi/`; el artefacto ejecutivo `data/powerbi/panama_news_powerbi.xlsx` sigue disponible como respaldo.

La regeneración por script es una ruta avanzada y explícita para CI o entrega:

```bash
./scripts/regenerate_snapshot.sh 10
```
