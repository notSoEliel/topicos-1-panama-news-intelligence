# Paquete Power BI

> Estado vigente (2026-07-18): el paquete canónico y el modelo Snowflake están
> verificados. El informe web original conserva aliases del modelo anterior; la
> migración visual completa de sus seis páginas sigue siendo una tarea aparte.

El pipeline genera un snapshot reproducible en `data/powerbi/`:

- `panama_news_powerbi.xlsx`: libro con todas las tablas del modelo.
- CSV individual por tabla.
- `manifest.json`: modo, fecha y cantidad de filas.
- `manifest.json` también lista `latest_run_id`, cantidad de corridas históricas y las relaciones del modelo.
- `MLModelMetrics.csv`: resultados de KMeans.
- `SnapshotInfo.csv`: identificacion del corte cargado.
- `LLMInsights.csv`: resumen ejecutivo, indicadores y preguntas sugeridas generadas por el proveedor LLM.
- `InsightEvidence.csv`: tabla puente normalizada entre cada insight y los artículos que lo respaldan.
- `panama_news_theme.json`: tema visual reproducible para aplicar la estética Midnight Luxury Newsroom.
- `HANDOFF_COMPUTER_USE.md`: contexto completo y prompt para terminar la publicación en Power BI Web con otra tarea.
- `DimRun.csv`: una fila por corrida publicada, con `is_latest_published`.
- `FactNews.csv`: incluye `is_latest_published` para identificar el corte actual aun al inspeccionar el CSV sin navegar la relacion.
- `FactNewsHistory.csv`: histórico completo separado para auditoría; no se carga como la fact principal del reporte.
- `FactSourceRun.csv`: cobertura y frescura por fuente y corrida.

## Carga en Power BI web desde Snowflake

1. Abrir el workspace `Semestral Topicos 1` y crear o editar el modelo semántico.
2. Elegir **Obtener datos > Snowflake**.
3. Usar el servidor configurado en la cuenta Snowflake, base `SNOWFLAKE_LEARNING_DB`, esquema `PANAMA_NEWS` y warehouse `TE1_WH`.
4. Seleccionar modo **Import** para esta etapa y cargar `FactNews`, `DimRun`, `FactSourceRun`, las dimensiones, `MLModelMetrics`, `SnapshotInfo` y `LLMInsights`.
5. Crear o revisar las relaciones descritas en `modelo_estrella.md`; incluir `InsightEvidence`.
6. Crear las medidas de `medidas.dax` en `FactNews`.
7. Construir las páginas descritas en `reporte_web.md` y aplicar el layout visual de `reporte_layout.md`.
8. En **Vista > Temas > Examinar temas**, importar `panama_news_theme.json` antes de ajustar las visuales.

El workbook `panama_news_powerbi.xlsx` queda como respaldo/plan alternativo para
una entrega que requiera archivo. No es el origen principal del modelo
publicado.

En las páginas ejecutivas aplica el filtro `DimRun[is_latest_published] = TRUE()` o usa las medidas con sufijo `Corte Actual`. El historial no se elimina: se analiza por separado en la página de trazabilidad.

## Estado de publicación web

La aplicación local publica las tablas al esquema Snowflake después de superar los gates. Power BI no ejecuta Scrapy ni Ollama: consume las tablas publicadas. El informe web existente debe considerarse una publicación anterior hasta conectarlo al esquema Snowflake y construir o revisar las visuales del blueprint.

- Modelo semantico publicado: `Panama News Intelligence Model`.
- Informe publicado: `Panama News Intelligence Semestral`.
- El blueprint objetivo define seis páginas con al menos cuatro visuales legibles y dos interacciones verificables por página. La definición vigente está en `reporte_layout.md`; la evidencia de auditoría distingue el modelo paralelo Snowflake del informe anterior.
- El detalle de las relaciones a crear está en `modelo_estrella.md` y también en `data/powerbi/manifest.json`.

El snapshot no contiene la clave de Groq. Los campos analíticos y `LLMInsights` son resultados calculados localmente por el pipeline y conservan `analysis_method`/`provider` para distinguir Groq, Ollama y heurística. El contrato de riesgo vigente es `risk-v2-0-100`: todos los componentes y el score están en 0–100.

## Actualizacion

La entrega usa snapshot documentado. El flujo recomendado es ejecutar desde Streamlit, revisar el trace y pulsar **Publicar snapshot Power BI**; ese botón publica primero en Snowflake y conserva el workbook como respaldo. Para una regeneración avanzada por script:

```bash
./scripts/regenerate_snapshot.sh 10
```

Con `GROQ_API_KEY`, el orden es Groq -> Ollama -> heurística; sin la clave, el orden es Ollama -> heurística. Después de publicar, se actualiza el modelo Snowflake y Power BI se refresca desde ese origen. Power BI no ejecuta Scrapy ni llama al LLM por sí solo.

Antes de importar el libro, validar el entregable localmente:

```bash
uv run python scripts/validate_deliverable.py
```
