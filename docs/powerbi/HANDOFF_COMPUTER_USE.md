# Handoff: Publicacion Power BI Web

> Documento de handoff histórico. El paquete Snowflake canónico ya está
> verificado; este archivo conserva el contexto para terminar la migración
> visual del informe web antiguo. Para el estado real, consultar
> [el cierre de auditoría](../audit/audit_closure_2026-07.md) y [el paquete Power BI](README.md).

## Objetivo

Completar la parte externa del examen semestral: importar el workbook actual en Power BI Web y construir/verificar un reporte ejecutivo interactivo. No modificar el proyecto de referencia ubicado en `TE1-Parcial2`.

## Proyecto

Ruta absoluta:

`/Users/eliel/Downloads/7mo Semestre/TE1/TE1-Semestral`

La aplicación operativa es Streamlit. En la integración Snowflake actual,
Streamlit publica el modelo y Power BI consume
`SNOWFLAKE_LEARNING_DB.PANAMA_NEWS`; Power BI no ejecuta Scrapy ni Ollama
automáticamente. El workbook local es respaldo.

## Estado implementado y verificado

- Auditoria de fuentes panamenas con evidencia local en `docs/sources/` y `data/audit/`.
- Cinco fuentes finales justificadas: Telemetro, La Prensa, Panama America, Mi Diario y Metro Libre.
- Scrapy como motor principal, con `robots.txt`, sitemaps, patrones URL, limites y cache.
- Groq principal; Ollama opcional; heuristica local explicable como ultimo fallback.
- NLP: TF-IDF, similitud coseno, KMeans, silhouette, temas emergentes y duplicados potenciales.
- Modo demo/offline explicito; no es fallback silencioso.
- Modelo estrella con `FactNews`, dimensiones, `DimRun`, `FactSourceRun`, `LLMInsights` y `MLModelMetrics`.
- Snapshot de referencia vigente: 50 artículos, 5 fuentes y todos los gates
  aprobados; el análisis por noticia quedó en `heuristic_fallback:llm_unavailable`
  y el insight ejecutivo en `ollama:gemma3:4b`.
- Tests actuales: `24 passed` con una advertencia de convergencia de sklearn en
  el caso de prueba de clustering pequeño.
- Validador actual: `uv run python scripts/validate_deliverable.py`.
- El estado de Git puede incluir cambios documentales locales; verificarlo antes
  de crear un commit o entregar el handoff.

## Archivos de entrega

- Workbook: `data/powerbi/panama_news_powerbi.xlsx`
- CSVs del modelo: `data/powerbi/*.csv`
- Manifest: `data/powerbi/manifest.json`
- Tema visual: `data/powerbi/panama_news_theme.json`
- Medidas: `docs/powerbi/medidas.dax`
- Relaciones: `docs/powerbi/modelo_estrella.md`
- Layout de paginas: `docs/powerbi/reporte_layout.md`
- Criterios web: `docs/powerbi/reporte_web.md`
- Instrucciones de importacion: `docs/powerbi/README.md`

## Trabajo pendiente en Power BI Web

1. Usar la sesion ya autenticada de Brave/Power BI Web.
2. Conectar el modelo semántico al conector Snowflake usando `am56580.mexico-central.azure.snowflakecomputing.com`, base `SNOWFLAKE_LEARNING_DB`, esquema `PANAMA_NEWS` y warehouse `TE1_WH`. Usar el workbook solo si se requiere el flujo alternativo por archivo.
3. Importarlo en el workspace `Semestral Topicos 1`.
4. Verificar las tablas y crear/revisar las relaciones de `manifest.json`.
5. Importar `panama_news_theme.json` desde **Vista > Temas > Examinar temas**.
6. Crear las medidas de `docs/powerbi/medidas.dax`.
7. Aplicar `DimRun[is_latest_published] = TRUE()` en las paginas ejecutivas para no mezclar snapshots historicos.
8. Construir o revisar seis páginas según `reporte_layout.md`:
   - Resumen ejecutivo
   - Riesgo y alertas
   - Temas y clusters
   - Calidad del modelo ML
   - Evidencia LLM
   - Cobertura y trazabilidad
9. Verificar segmentadores, seleccion cruzada, drill-through o vista de detalle, tarjetas KPI y evidencia LLM.
10. Tomar capturas del reporte final y confirmar que no haya paginas vacias ni datos de un modelo anterior.

## Restricciones

- No afirmar que Power BI Web esta terminado hasta comprobar visualmente el reporte importado.
- No reemplazar el snapshot live con dataset demo/offline sin mostrar el modo.
- No borrar el historial ni los archivos de auditoria.
- No modificar `TE1-Parcial2`.

## Prompt para una nueva tarea

```text
Continua el proyecto del examen semestral en:
/Users/eliel/Downloads/7mo Semestre/TE1/TE1-Semestral

Lee primero docs/powerbi/HANDOFF_COMPUTER_USE.md y docs/powerbi/README.md.
Usa Computer Use para operar Brave en segundo plano, sin tomar el control visible de la ventana si la herramienta lo permite. El objetivo pendiente es importar data/powerbi/panama_news_powerbi.xlsx en el workspace de Power BI Web "Semestral Topicos 1", importar data/powerbi/panama_news_theme.json, crear/revisar las relaciones y medidas DAX, y construir/verificar las seis paginas descritas en docs/powerbi/reporte_layout.md.

No modifiques TE1-Parcial2. No declares terminado Power BI hasta verificar visualmente que las paginas tienen visualizaciones legibles e interactivas. Conserva el filtro DimRun[is_latest_published] = TRUE() en las paginas ejecutivas. Al finalizar, toma capturas o deja evidencia de cada pagina, ejecuta uv run python -m pytest -q y uv run python scripts/validate_deliverable.py, y crea un commit descriptivo.
```
