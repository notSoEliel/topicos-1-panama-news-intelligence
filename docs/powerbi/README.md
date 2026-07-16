# Paquete Power BI

El pipeline genera un snapshot reproducible en `data/powerbi/`:

- `panama_news_powerbi.xlsx`: libro con todas las tablas del modelo.
- CSV individual por tabla.
- `manifest.json`: modo, fecha y cantidad de filas.
- `MLModelMetrics.csv`: resultados de KMeans.
- `SnapshotInfo.csv`: identificacion del corte cargado.
- `LLMInsights.csv`: resumen ejecutivo, indicadores y preguntas sugeridas generadas por el proveedor LLM.
- `DimRun.csv`: una fila por corrida publicada, con `is_latest_published`.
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

## Evidencia de publicacion

La carga inicial fue verificada en el workspace institucional `Semestral Topicos 1`, pero su primer diseño web era una prueba mínima de conexión y no debe presentarse como la versión final del dashboard.

- Modelo semantico publicado: `Panama News Intelligence Model`.
- Informe publicado: `Panama News Intelligence Semestral`.
- El informe conserva seis páginas nombradas. La página ejecutiva fue ajustada para incluir métricas y gráficos; las páginas restantes deben mantenerse con el mismo criterio de densidad visual descrito en `reporte_layout.md`.
- El detalle de las relaciones activas verificadas en la vista de modelo está en `modelo_estrella.md`.

El snapshot no contiene la clave de Groq. Los campos analíticos y `LLMInsights` son resultados calculados localmente por el pipeline y conservan `analysis_method`/`provider` para distinguir Groq, Ollama y heurística.

## Actualizacion

La entrega usa snapshot documentado. El flujo recomendado es ejecutar desde Streamlit, revisar el trace y pulsar **Publicar snapshot Power BI**. Para una regeneración avanzada por script:

```bash
./scripts/regenerate_snapshot.sh 10
```

Con `GROQ_API_KEY`, el orden es Groq -> Ollama -> heurística; sin la clave, el orden es Ollama -> heurística. Después se reemplaza el libro en OneDrive/Power BI web y se conserva la fecha de `SnapshotInfo`. Power BI no ejecuta Scrapy ni llama al LLM por sí solo.
