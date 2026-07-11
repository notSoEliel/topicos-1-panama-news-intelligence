# Paquete Power BI

El pipeline genera un snapshot reproducible en `data/powerbi/`:

- `panama_news_powerbi.xlsx`: libro con todas las tablas del modelo.
- CSV individual por tabla.
- `manifest.json`: modo, fecha y cantidad de filas.
- `MLModelMetrics.csv`: resultados de KMeans.
- `SnapshotInfo.csv`: identificacion del corte cargado.

## Carga en Power BI web

1. Guardar `panama_news_powerbi.xlsx` en OneDrive o SharePoint. El tenant actual rechaza la carga directa de libros desde carpetas locales.
2. Abrir el workspace `Semestral Topicos 1`.
3. Seleccionar **Importar > Informe, informe paginado o libro > OneDrive**.
4. Seleccionar `Panama News Intelligence Semestral/panama_news_powerbi.xlsx`.
5. Verificar las tablas `FactNews`, `DimDate`, `DimSource`, `DimCategory`, `DimSentiment`, `DimCriticality`, `DimCluster` y `DimAnalysisMethod`.
6. Crear o revisar las relaciones descritas en `modelo_estrella.md`.
7. Crear las medidas de `medidas.dax` en `FactNews`.
8. Construir las paginas descritas en `reporte_web.md`.

## Evidencia de publicacion

La carga fue verificada en el workspace institucional `Semestral Topicos 1`.

- Modelo semantico publicado: `Panama News Intelligence Model`.
- Informe publicado: `Panama News Intelligence Semestral`.
- El informe conserva seis paginas nombradas y visuales funcionales para noticias, clusters, ML, riesgo, alertas y fuentes.
- El detalle de las ocho relaciones activas verificadas en la vista de modelo esta en `reporte_web.md`.

El snapshot no contiene la clave de Groq. Los campos analiticos ya fueron calculados localmente por el pipeline y conservan `analysis_method` para distinguir Groq, Ollama y heuristica.

## Actualizacion

La entrega usa snapshot documentado. Para una nueva carga se ejecuta el pipeline, se reemplaza el libro en Power BI web y se conserva la fecha de `SnapshotInfo`. No se presenta como actualizacion automatica.
