# Panama News Intelligence

![Python](https://img.shields.io/badge/Python-%3E%3D3.12-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.58%2B-FF4B4B?logo=streamlit&logoColor=white)
![Snowflake](https://img.shields.io/badge/Snowflake-ready-29B5E8?logo=snowflake&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-modelo%20documentado-F2C811?logo=powerbi&logoColor=111111)
![Tests](https://img.shields.io/badge/tests-24%20passing-2EA44F)
![Docs](https://img.shields.io/badge/docs-canonicas-6f42c1)

Sistema académico de inteligencia de noticias panameñas. Audita fuentes antes
de extraer, ejecuta spiders Scrapy específicos, normaliza artículos, analiza
riesgo con Groq/Ollama/heurísticas, agrega NLP semántico y expone resultados en
Streamlit. Las corridas live validadas se publican en Snowflake para consumo de
Power BI; el paquete CSV/Excel queda como respaldo reproducible.

> Estado del snapshot documentado: 50 noticias, 5 fuentes, 16 tablas
> publicadas y 24 pruebas aprobadas,
> corrida `RUN-20260717T015153Z-REPROC-d03e8749`. Los números son un corte, no
> una garantía de la siguiente ejecución.

## Inicio rápido

Requisitos: Python 3.12+, [uv](https://docs.astral.sh/uv/), acceso a internet
para auditoría/live scraping y credenciales solo para los proveedores que se
quieran activar.

```bash
uv sync
cp .env.example .env
uv run streamlit run main.py
```

La aplicación abre en una pantalla de preparación. El pipeline no corre solo:
se eligen modo, fuentes, límite, ventana y proveedores, y luego se pulsa
**Ejecutar monitoreo**.

Para una verificación local completa:

```bash
uv run python -m pytest -q
uv run python -m compileall src main.py
uv run python scripts/validate_deliverable.py
```

Para auditar fuentes o comprobar Snowflake:

```bash
uv run python -m src.audit.run_source_audit
uv run python -m src.ingestion.run_scrapy
uv run python scripts/snowflake_healthcheck.py
```

## Arquitectura en una mirada

```text
auditoría de fuentes
        ↓
robots + sitemaps + spider Scrapy aislado
        ↓
normalización + article_key/observation_key
        ↓
Groq → Ollama → heurística local
        ↓
contrato de riesgo 0–100 + TF-IDF/KMeans + gates
        ↓
Streamlit: borrador, trace, filtros y revisión humana
        ↓ botón explícito de publicación
Snowflake: historial, snapshot actual, métricas y evidencia
        ↓
Power BI: modelo estrella y seis páginas ejecutivas
```

Reglas operativas importantes:

- `demo/offline` es explícito y no puede contaminar el historial publicable.
- Una corrida live se archiva en `data/runs/<run_id>/` como evidencia local.
- Solo una corrida que supera todos los gates puede publicarse.
- El LLM redacta; las cifras, contratos, gates y evidencia se calculan o
  validan localmente.
- Un silhouette bajo se presenta como resultado exploratorio, no como
  predicción.

## Configuración

`.env.example` contiene nombres de variables, nunca valores reales:

```dotenv
GROQ_API_KEY=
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

Para Snowflake, `externalbrowser` es el valor recomendado. La contraseña solo
se usa si se selecciona explícitamente el autenticador Snowflake y debe vivir
únicamente en el `.env` local.

## Mapa de documentación

La entrada canónica es [docs/README.md](docs/README.md). Desde allí se puede
seguir una ruta según la tarea:

| Necesidad | Documento principal |
|---|---|
| Entender todo el sistema | [Documento maestro](docs/enterprise/DOCUMENTACION_COMPLETA_SEMESTRAL.md) |
| Instalar y ejecutar | [Entorno y variables](docs/reference/environment.md) y [manual de usuario](docs/user_guide/user_manual.md) |
| Entender el pipeline | [Pipeline paso a paso](docs/pipeline/pipeline_step_by_step.md) |
| Auditar o añadir una fuente | [Auditoría de fuentes](docs/sources/auditoria_fuentes.md) |
| Entender contratos y granularidad | [Contratos de datos](docs/reference/data_contracts.md) |
| Revisar Streamlit | [Secciones del dashboard](docs/user_guide/dashboard_sections.md) |
| Revisar Snowflake | [Etapa Snowflake](docs/snowflake_stage1.md) |
| Preparar Power BI | [Paquete Power BI](docs/powerbi/README.md) |
| Ver decisiones y límites | [Arquitectura](docs/architecture/README.md) y [limitaciones](docs/defense/limitations_and_risks.md) |
| Preparar la defensa | [Guía de defensa](docs/defense/defense_guide.md) |

Los documentos con fecha de referencia se consideran cortes históricos; cuando
una afirmación difiere del código, prevalecen el código, el manifiesto actual y
`docs/audit/audit_closure_2026-07.md`.

## Estructura del repositorio

```text
main.py                    UI Streamlit y orquestación de interacción
src/audit/                 auditoría de robots, sitemaps y fuentes
src/ingestion/             settings, worker y spider Scrapy
src/analysis/              contratos, riesgo, LLM, heurística, ML y asistente
src/powerbi/               FactNews, dimensiones, historial y workbook
src/storage/               contrato tipado y repositorio Snowflake
src/ui/                    tema y componentes visuales
scripts/                   regeneración, healthcheck y validación
tests/                     contratos de auditoría, Power BI y Snowflake
data/                      demo, auditoría, análisis, runs y paquete Power BI
docs/                      documentación canónica organizada por propósito
```

## Flujo de publicación

1. Ejecutar una corrida live desde Streamlit.
2. Revisar cobertura, trace, método de análisis y gates.
3. Pulsar **Publicar snapshot Power BI**.
4. Archivar la corrida localmente y construir el paquete canónico.
5. Publicar las tablas en `SNOWFLAKE_LEARNING_DB.PANAMA_NEWS`.
6. Refrescar Power BI desde Snowflake y filtrar por
   `DimRun[is_latest_published] = TRUE()`.

Snowflake es el origen principal del modelo publicado. `data/powerbi/*.csv` y
`panama_news_powerbi.xlsx` son respaldos reproducibles, no el flujo operativo
preferido.

## Fuentes seleccionadas

La selección se calcula a partir de auditoría técnica y cobertura editorial.
Las fuentes aprobadas actuales son Telemetro, La Prensa, Panama America, Mi
Diario y Metro Libre. Las fichas individuales, muestras de sitemap y puntajes
están en [docs/sources](docs/sources/) y `data/audit/`.

Scrapy respeta `robots.txt`, usa sitemaps auditados, limita URLs, aplica delay,
timeout, retries y user-agent identificable. RSS no es un fallback automático.

## Estado conocido

- El contrato vigente de riesgo es `risk-v2-0-100` y usa escala 0–100.
- La publicación multi-tabla de Snowflake requiere endurecer y verificar
  explícitamente `autocommit=False` antes de tratarla como transacción atómica.
- El informe Power BI antiguo y el modelo paralelo Snowflake no son todavía la
  misma publicación visual; el cierre de auditoría documenta esa diferencia.
- Las alertas y los clusters requieren revisión humana cuando los datos son
  escasos o el silhouette es bajo.

## Licencia y uso

Proyecto académico interno. Respeta los términos de uso y `robots.txt` de cada
fuente; no está diseñado para scraping masivo ni para tomar decisiones
automáticas sobre personas o entidades.
