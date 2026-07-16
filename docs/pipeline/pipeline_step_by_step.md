# Pipeline Paso a Paso

Fecha de referencia: 3 de julio de 2026.

## Funcion principal

El pipeline inicia en `run_pipeline` dentro de `src/pipeline.py`. Devuelve un `PipelineResult` con dataset, trace, modo y metodo de analisis.

## Paso 1: Configuracion desde UI

`main.py` permite configurar:

- modo demo/offline o live scraping
- fuentes aprobadas
- limite de URLs por fuente
- uso de Groq
- fallback Ollama

El pipeline no corre al abrir la app. Solo inicia con **Ejecutar monitoreo**.

## Paso 2: Carga de datos

### Modo demo/offline

`load_demo_dataset` carga `data/demo/noticias_demo.csv`. El trace indica explicitamente que es modo demo/offline.

### Modo live scraping

`run_live_scraping` lanza un worker de Scrapy en un proceso hijo aislado con `ApprovedNewsSpider`. El aislamiento es importante en Streamlit: cada rerun obtiene un reactor Twisted nuevo y evita `ReactorNotRestartable`. El spider:

1. Solicita sitemap auditado por fuente.
2. Descomprime sitemap `.gz` cuando aplica.
3. Filtra URLs por secciones validas y patrones reales.
4. Extrae articulo con selectores por fuente.
5. Normaliza con `normalize_article`.

## Paso 3: Análisis LLM y fallback

`enrich_articles` recorre cada articulo y llama `analyze_article`.

Orden:

1. Groq si `GROQ_API_KEY` existe y `use_groq=True`.
2. Ollama si Groq falla o no está disponible y `allow_ollama=True`.
3. Heurística local como último fallback explicable.

Además, `generate_executive_insight` produce una lectura ejecutiva sobre el conjunto completo y la exporta a `data/analysis/llm_insights.json` y `data/powerbi/LLMInsights.csv`. El LLM redacta; los indicadores numéricos se calculan en Python/DAX para que sean auditables.

Los análisis exitosos de Groq u Ollama se guardan en `data/cache/analysis/` con una clave que depende del contenido, proveedor, modelo y versión del prompt. La heurística no se guarda como si fuera LLM. El insight conserva `evidence_article_keys` para identificar la evidencia usada.

## Paso 4: NLP semantico

`add_semantic_features` agrega:

- clusters KMeans
- keywords TF-IDF
- similitud coseno
- posibles duplicados
- articulos similares

## Paso 5: Dashboard

`main.py` renderiza:

- metricas ejecutivas
- metricas de ML y asistente de datos
- graficos
- alertas
- vista individual
- estado por fuente
- trace log

## Paso 6: Validación, publicación y modelo estrella

Después del análisis, `PipelineResult` valida filas, URLs únicas, fechas válidas, cobertura y método de análisis. Las corridas live quedan archivadas como borradores trazables; el modo demo permanece en memoria para no contaminar `data/runs`. La publicación sigue siendo una acción explícita y actualiza `FactNews`, dimensiones, `DimRun`, `FactSourceRun`, `MLModelMetrics`, `SnapshotInfo` y `LLMInsights` en `data/powerbi/`.

El workbook se carga como snapshot documentado en Power BI web mediante OneDrive/SharePoint. Power BI no vuelve a ejecutar Scrapy ni llama al LLM por sí solo; una nueva corrida se hace en Streamlit y luego se vuelve a publicar el workbook.

## Trazabilidad

Cada fase reporta mensajes mediante `progress` y `trace`. La UI muestra estado progresivo durante la ejecucion y trace completo al final.
