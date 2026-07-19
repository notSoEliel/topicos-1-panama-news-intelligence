# Documentacion Completa del Proyecto

## Panama News Intelligence Semestral

| Campo | Valor |
|---|---|
| Tipo | Proyecto academico aplicado |
| Contexto academico | Semestral de Topicos Especiales 1 |
| Tema | Sistema inteligente de monitoreo y analisis de noticias panamenas con scraping especifico, LLM y NLP semantico |
| Fecha documental | 18 de julio de 2026 |
| Version documental | 2.0 |
| Stack principal | Python, Scrapy, Streamlit, Groq, Ollama, pandas, Plotly, scikit-learn, Snowflake, Power BI |
| Repositorio local | `TE1-Semestral` |

## Indice

1. [Resumen ejecutivo](#resumen-ejecutivo)
2. [Objetivos](#objetivos)
3. [Alcance](#alcance)
4. [Arquitectura general](#arquitectura-general)
5. [Dependencias](#dependencias)
6. [Inventario de archivos](#inventario-de-archivos)
7. [Pipeline detallado](#pipeline-detallado)
8. [Scraping especifico](#scraping-especifico)
9. [Analisis LLM y confiabilidad](#analisis-llm-y-confiabilidad)
10. [ML/NLP semantico](#mlnlp-semantico)
11. [Modelo estrella y Power BI](#modelo-estrella-y-power-bi)
12. [Dashboard y guia de usuario](#dashboard-y-guia-de-usuario)
13. [Modo demo/offline](#modo-demooffline)
14. [Snowflake y publicacion](#snowflake-y-publicacion)
15. [Trazabilidad](#trazabilidad)
16. [Pruebas y comandos](#pruebas-y-comandos)
17. [Limitaciones](#limitaciones)
18. [Defensa tecnica](#defensa-tecnica)
19. [Glosario](#glosario)

## Resumen ejecutivo

Panama News Intelligence Semestral es un proyecto academico aplicado que implementa un sistema de monitoreo de noticias panamenas. El sistema audita fuentes, extrae articulos con Scrapy, normaliza datos, analiza contenido con Groq/Ollama/heuristicas y agrega una capa de NLP semantico para detectar clusters, temas emergentes y noticias similares.

La solucion esta disenada para ser defendible: cada fuente tiene evidencia de auditoria, el scraping respeta limites, el modo demo/offline es transparente y el dashboard muestra trace log de ejecucion.

## Objetivos

### Objetivo general

Construir un sistema inteligente que recopile, analice y visualice noticias panamenas para apoyar monitoreo ejecutivo de riesgo, sentimiento, categorias y temas emergentes.

### Objetivos especificos

- Auditar fuentes antes de extraer datos.
- Implementar scraping especifico con Scrapy.
- Clasificar noticias con LLM y fallback explicable.
- Aplicar NLP semantico con TF-IDF, similitud coseno y KMeans.
- Presentar resultados en un dashboard interactivo.
- Crear un modelo estrella y un reporte interactivo en Power BI web.
- Permitir consultas de datos en lenguaje natural con Groq y resultados calculados localmente.
- Mantener trazabilidad tecnica para defensa academica.

## Alcance

Incluye:

- Auditoria de medios panamenos.
- Spiders para fuentes aprobadas.
- Modo demo/offline explicito.
- Analisis LLM con Groq y fallback.
- Heuristicas locales.
- ML/NLP semantico.
- Dashboard Streamlit.
- Publicación tipada en Snowflake y paquete reproducible para Power BI.
- Documentacion tecnica, usuario y defensa.

No incluye:

- Scraping masivo.
- RSS como fallback automatico.
- Garantia productiva ante cambios futuros de HTML.

## Arquitectura general

```mermaid
flowchart TD
  UI["main.py / Streamlit"] --> P["run_pipeline"]
  P --> M{"Modo"}
  M -->|Demo/offline| D["data/demo/noticias_demo.csv"]
  M -->|Live scraping| S["Scrapy + sitemaps auditados"]
  S --> N["normalize_article"]
  D --> L["enrich_articles"]
  N --> L
  L --> G{"Groq disponible"}
  G -->|Si| GA["Groq JSON analysis"]
  G -->|No| O{"Ollama fallback"}
  O -->|Si| OA["Ollama JSON analysis"]
  O -->|No| H["heuristic_analyze"]
  GA --> ML["add_semantic_features"]
  OA --> ML
  H --> ML
  ML --> DASH["Dashboard: metricas, graficos, alertas, trace"]
  DASH --> V{"Gates aprobados"}
  V -->|No| REVIEW["Borrador live + revisión humana"]
  V -->|Sí| PKG["Paquete Power BI + archive_run"]
  PKG --> SF["Snowflake: historial y snapshot"]
  SF --> BI["Power BI: modelo estrella y seis páginas"]
```

Referencia ampliada: [Arquitectura](../architecture/README.md).

## Dependencias

Las dependencias principales son:

- `scrapy`: scraping profesional.
- `groq`: proveedor LLM principal.
- `requests`: Ollama y auditoria HTTP.
- `python-dotenv`: variables de entorno.
- `pandas`: estructuras tabulares.
- `plotly`: graficos.
- `streamlit`: dashboard.
- `scikit-learn`: TF-IDF, similitud coseno y KMeans.
- `python-dateutil`: fechas.
- `snowflake-connector-python`: healthcheck y publicación tipada.
- `openpyxl`: workbook reproducible de respaldo.
- `keyring`: soporte de credenciales del conector cuando el entorno lo habilita.

Detalle completo: [Dependencias y uso real](../reference/dependencies.md).

## Inventario de archivos

Los archivos principales son:

- `main.py`: UI y dashboard.
- `src/pipeline.py`: orquestador.
- `src/ingestion/*`: scraping.
- `src/analysis/*`: LLM, heuristicas, ML y alertas.
- `src/audit/*`: auditoria de fuentes.
- `src/ui/*`: estilos y componentes.
- `src/storage/*`: esquema explícito y repositorio Snowflake.
- `scripts/*` y `tests/*`: operación, validación y contratos.
- `data/*`: evidencia, demo y salidas.

Detalle completo: [Inventario de archivos](../reference/file_inventory.md).

## Pipeline detallado

El pipeline inicia desde la UI y llama `run_pipeline`.

1. Lee configuracion del usuario.
2. Decide modo demo/offline o live scraping.
3. Carga CSV demo o ejecuta Scrapy.
4. Normaliza articulos.
5. Ejecuta analisis LLM/fallback.
6. Agrega NLP semantico.
7. Devuelve `PipelineResult`.
8. Renderiza dashboard.

Detalle completo: [Pipeline paso a paso](../pipeline/pipeline_step_by_step.md).

## Scraping especifico

El scraping se basa en auditoria previa. Cada fuente aprobada tiene:

- sitemap auditado
- secciones validas
- patrones reales de URL
- selectores por fuente
- limites de crawling
- respeto a robots.txt

RSS no se usa como fallback automatico. BeautifulSoup no se usa como motor base.

Detalle completo: [Flujo de scraping](../pipeline/scraping_flow.md).

## Analisis LLM y confiabilidad

El analisis usa:

1. Groq como proveedor principal.
2. Ollama como fallback local opcional.
3. Heuristica como ultimo fallback explicable.

La salida del LLM no se acepta ciegamente. `_merge_analysis` valida categoria, sentimiento, criticidad, riesgo, temas y texto. Groq se configura con JSON y temperatura 0.

Detalle completo: [Analisis LLM y confiabilidad](../pipeline/llm_analysis.md).

## ML/NLP semantico

La capa semantica usa:

- TF-IDF para vectorizar texto.
- Similitud coseno para encontrar noticias similares.
- KMeans para agrupar temas.
- Keywords por cluster para explicar agrupaciones.

Esto permite detectar cobertura parecida, posibles duplicados y temas emergentes.

Detalle completo: [ML/NLP semantico](../pipeline/semantic_ml.md).

## Modelo estrella y Power BI

El pipeline genera una `FactNews` y las dimensiones `DimDate`, `DimSource`, `DimCategory`, `DimSentiment`, `DimCriticality`, `DimAlertPriority`, `DimCluster`, `DimAnalysisMethod` y `DimRun`. `FactSourceRun` registra frescura por fuente y corrida. Tambien exporta `MLModelMetrics`, `SnapshotInfo` y `LLMInsights` como contexto auditable.

`FactNewsHistory` conserva observaciones históricas, `InsightEvidence` conecta
cada insight con sus artículos de respaldo y `_PUBLISH_LOG` registra el estado
de publicación en Snowflake. El workbook y el diseño del reporte están en
`data/powerbi/` y `docs/powerbi/`; Snowflake es el origen principal del modelo
publicado y el workbook queda como respaldo reproducible.

## Dashboard y guia de usuario

La app inicia en pantalla de preparacion y no ejecuta el pipeline automaticamente. El usuario ajusta fuentes, modo, limite y proveedores. Luego ejecuta monitoreo manualmente.

Secciones:

- Resumen.
- Clusters.
- Alertas.
- Noticias.
- Estado fuentes.
- Historial.
- Asistente de datos en lenguaje natural.
- Trace Log.

Detalle completo: [Manual de usuario](../user_guide/user_manual.md) y [Secciones del dashboard](../user_guide/dashboard_sections.md).

## Modo demo/offline

El modo demo/offline carga `data/demo/noticias_demo.csv`. No oculta fallas del scraping vivo. La UI y el trace lo muestran de forma explicita.

Detalle: [Modos de demo](../user_guide/demo_modes.md).

## Snowflake y publicacion

Una corrida live validada se archiva localmente y puede publicarse con el botón
**Publicar snapshot Power BI**. `SnowflakeConfig` usa `externalbrowser` por
defecto; `SnowflakeRepository` verifica tipos, crea el esquema si hace falta,
carga el paquete con `write_pandas` y conserva el último corte mediante
`DimRun[is_latest_published]`. Las funciones de publicación rechazan el modo
demo. La documentación de etapa y la limitación transaccional están en
[snowflake_stage1.md](../snowflake_stage1.md).

## Trazabilidad

La trazabilidad se logra con:

- auditoria en `docs/sources/`
- evidencia en `data/audit/`
- trace log del pipeline
- `analysis_method`
- `extraction_method`
- estado por fuente y corrida

Esto permite defender que cada resultado tiene origen y metodo identificable.

## Pruebas y comandos

```bash
uv sync
uv run python -m compileall src main.py
uv run python -m pytest -q
uv run python -m src.audit.run_source_audit
uv run python -m src.ingestion.run_scrapy
uv run python scripts/snowflake_healthcheck.py
uv run python scripts/validate_deliverable.py
uv run streamlit run main.py
```

## Limitaciones

- Los sitios pueden cambiar HTML o sitemaps.
- Groq requiere clave.
- Ollama requiere servicio local.
- La heuristica no entiende contexto profundo.
- TF-IDF mide similitud lexical.
- KMeans puede variar con datasets pequenos y un silhouette bajo debe interpretarse como agrupacion exploratoria.

Detalle: [Limitaciones y riesgos](../defense/limitations_and_risks.md).

## Defensa tecnica

Argumentos principales:

- La seleccion de fuentes se basa en auditoria documentada.
- Scrapy es mas apropiado que scraping ad hoc.
- Groq + fallback mejora resiliencia.
- Las heuristicas aportan explicabilidad.
- TF-IDF/KMeans es ML defendible y suficiente para el alcance academico.
- La UI muestra modo, trace y explicacion por noticia.

Guias:

- [Guia de defensa](../defense/defense_guide.md)
- [Preguntas tecnicas](../defense/technical_questions.md)
- [Guion de demo 5-7 minutos](../defense/demo_script.md)

## Glosario

- **Scraping:** extraccion automatizada de datos desde sitios web.
- **robots.txt:** archivo que declara reglas de acceso para bots.
- **Sitemap:** archivo XML con URLs publicadas por un sitio.
- **LLM:** modelo de lenguaje grande usado para analisis semantico.
- **Fallback:** mecanismo alterno si falla el metodo principal.
- **Heuristica:** regla local explicable basada en terminos y pesos.
- **TF-IDF:** metodo para ponderar importancia de palabras en documentos.
- **Similitud coseno:** medida de cercania entre vectores.
- **KMeans:** algoritmo de clustering.
- **Cluster:** grupo de noticias semanticamente relacionadas.
- **Trace log:** registro paso a paso de ejecucion.
