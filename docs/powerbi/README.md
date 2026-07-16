# Paquete Power BI

El pipeline genera un snapshot reproducible en `data/powerbi/`:

- `panama_news_powerbi.xlsx`: libro con todas las tablas del modelo.
- CSV individual por tabla.
- `manifest.json`: modo, fecha y cantidad de filas.
- `manifest.json` también lista `latest_run_id`, cantidad de corridas históricas y las relaciones del modelo.
- `MLModelMetrics.csv`: resultados de KMeans.
- `SnapshotInfo.csv`: identificacion del corte cargado.
- `LLMInsights.csv`: resumen ejecutivo, indicadores y preguntas sugeridas generadas por el proveedor LLM.
- `panama_news_theme.json`: tema visual reproducible para aplicar la estética Midnight Luxury Newsroom.
- `HANDOFF_COMPUTER_USE.md`: contexto completo y prompt para terminar la publicación en Power BI Web con otra tarea.
- `DimRun.csv`: una fila por corrida publicada, con `is_latest_published`.
- `FactNews.csv`: incluye `is_latest_published` para identificar el corte actual aun al inspeccionar el CSV sin navegar la relacion.
- `FactNewsHistory.csv`: histórico completo separado para auditoría; no se carga como la fact principal del reporte.
- `FactSourceRun.csv`: cobertura y frescura por fuente y corrida.

## Carga en Power BI web

1. Guardar `panama_news_powerbi.xlsx` en OneDrive o SharePoint. El tenant actual rechaza la carga directa de libros desde carpetas locales.
2. Abrir el workspace `Semestral Topicos 1`.
3. Seleccionar **Importar > Informe, informe paginado o libro > OneDrive**.
4. Seleccionar `Panama News Intelligence Semestral/panama_news_powerbi.xlsx`.
5. Verificar las tablas `FactNews`, `DimRun`, `FactSourceRun`, las dimensiones, `MLModelMetrics`, `SnapshotInfo` y `LLMInsights`.
6. Crear o revisar las relaciones descritas en `modelo_estrella.md`.
7. Crear las medidas de `medidas.dax` en `FactNews`.
8. Construir las paginas descritas en `reporte_web.md` y aplicar el layout visual de `reporte_layout.md`.
9. En **Vista > Temas > Examinar temas**, importar `panama_news_theme.json` antes de ajustar las visuales.

En las páginas ejecutivas aplica el filtro `DimRun[is_latest_published] = TRUE()` o usa las medidas con sufijo `Corte Actual`. El historial no se elimina: se analiza por separado en la página de trazabilidad.

## Estado de publicación web

El workbook local actual fue generado y validado con una corrida live de Scrapy + Ollama. La carga o reemplazo del informe en Power BI web es una acción manual del usuario porque Power BI web no ejecuta el pipeline local automáticamente. El informe web existente debe considerarse una publicación anterior hasta importar este workbook y construir o revisar las visuales del blueprint.

- Modelo semantico publicado: `Panama News Intelligence Model`.
- Informe publicado: `Panama News Intelligence Semestral`.
- El blueprint objetivo define seis páginas con al menos cuatro visuales legibles y dos interacciones verificables por página.
- El detalle de las relaciones a crear está en `modelo_estrella.md` y también en `data/powerbi/manifest.json`.

El snapshot no contiene la clave de Groq. Los campos analíticos y `LLMInsights` son resultados calculados localmente por el pipeline y conservan `analysis_method`/`provider` para distinguir Groq, Ollama y heurística.

## Actualizacion

La entrega usa snapshot documentado. El flujo recomendado es ejecutar desde Streamlit, revisar el trace y pulsar **Publicar snapshot Power BI**. Para una regeneración avanzada por script:

```bash
./scripts/regenerate_snapshot.sh 10
```

Con `GROQ_API_KEY`, el orden es Groq -> Ollama -> heurística; sin la clave, el orden es Ollama -> heurística. Después se reemplaza el libro en OneDrive/Power BI web y se conserva la fecha de `SnapshotInfo`. Power BI no ejecuta Scrapy ni llama al LLM por sí solo.

Antes de importar el libro, validar el entregable localmente:

```bash
uv run python scripts/validate_deliverable.py
```
