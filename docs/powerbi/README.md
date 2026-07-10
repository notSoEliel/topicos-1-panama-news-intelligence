# Paquete Power BI

El pipeline genera un snapshot reproducible en `data/powerbi/`:

- `panama_news_powerbi.xlsx`: libro con todas las tablas del modelo.
- CSV individual por tabla.
- `manifest.json`: modo, fecha y cantidad de filas.
- `MLModelMetrics.csv`: resultados de KMeans.
- `SnapshotInfo.csv`: identificacion del corte cargado.

## Carga en Power BI web

1. Abrir el workspace `Semestral Topicos 1`.
2. Seleccionar **Nuevo elemento** o **Obtener datos**.
3. Cargar `panama_news_powerbi.xlsx` como modelo semantico de importacion.
4. Verificar las tablas `FactNews`, `DimDate`, `DimSource`, `DimCategory`, `DimSentiment`, `DimCriticality`, `DimCluster` y `DimAnalysisMethod`.
5. Crear o revisar las relaciones descritas en `modelo_estrella.md`.
6. Crear las medidas de `medidas.dax` en `FactNews`.
7. Construir las paginas descritas en `reporte_web.md`.

El snapshot no contiene la clave de Groq. Los campos analiticos ya fueron calculados localmente por el pipeline y conservan `analysis_method` para distinguir Groq, Ollama y heuristica.

## Actualizacion

La entrega usa snapshot documentado. Para una nueva carga se ejecuta el pipeline, se reemplaza el libro en Power BI web y se conserva la fecha de `SnapshotInfo`. No se presenta como actualizacion automatica.
