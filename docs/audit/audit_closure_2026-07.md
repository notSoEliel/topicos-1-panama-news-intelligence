# Cierre de auditoría — 2026-07-17

## Estado

La remediación de datos y Snowflake está cerrada. Se ejecutó **Actualizar objetos visuales** en el informe Power BI Web sin modificar visuales ni layout. Después del refresh, el informe original siguió mostrando `NEWS_COUNT`, `CRITICAL_ALERT_VALUE` y el esquema de fechas corto; por tanto ese modelo semántico no absorbió el esquema nuevo. Como verificación aislada se creó el modelo semántico paralelo `Panama News Intelligence - Snowflake v2 canonical`, dataset `a6be979b-d605-4b08-ba32-e45d0d2608a6`, cargado desde Snowflake con 15 tablas canónicas. En ese informe paralelo se creó un KPI temporal con `SUM(FACTNEWS[ARTICLE_COUNT])`: mostró `50,00`, se pulsó **Actualizar** y volvió a mostrar `50,00`, coincidiendo con Snowflake. El KPI fue retirado inmediatamente y no se guardó ningún cambio visual permanente. El informe original no fue rediseñado ni alterado.

Se hizo además una inspección de solo lectura del informe original: Power BI expone las seis páginas esperadas (`Resumen ejecutivo`, `Riesgo y alertas`, `Temas y clusters`, `Calidad del modelo ML`, `Evidencia LLM` y `Cobertura y trazabilidad`) y no mostró errores ni visuales vacíos durante la navegación. Esta evidencia confirma existencia y carga del informe, pero no conformidad con el contrato canónico: las páginas todavía dependen del modelo antiguo y sus aliases (`NEWS_COUNT`, `CRITICAL_ALERT_VALUE`, `DATE_KEY`).

## Evidencia por punto

| ID | Estado actual | Evidencia | Por qué se considera así |
|---|---|---|---|
| A01 | Hecho | `src/analysis/contracts.py`; 23 pruebas; `FactNews` publicado con `risk-v2-0-100` y `score_scale=100` | El proveedor, fallback y validador comparten contrato explícito y no convierten escalas ambiguas. |
| A02 | Hecho | `src/powerbi/export.py`; `FactNews.PUBLISHED_AT_PANAMA` es `TIMESTAMP_TZ` con `-05:00` | La hora local y el `date_key` se derivan del instante UTC convertido a America/Panama. |
| A03 | Hecho | `src/storage/schema.py`; consulta de `INFORMATION_SCHEMA` posterior a publicación | Snowflake usa tipos explícitos para fechas, timestamps, claves, métricas y booleanos. |
| A04 | Hecho | `DimDate.csv` y Snowflake: 365 filas, 2026-01-01 a 2026-12-31 | El calendario es continuo, español y usable aunque no haya noticias cada día. |
| A05 | Hecho | `scripts/validate_deliverable.py`; alias prohibidos ausentes en `FactNews` | El paquete solo expone campos canónicos para medidas y visuales. |
| A06 | Hecho en datos | `docs/powerbi/medidas.dax`; invariantes de prioridad y revisión en tests | La semántica está definida y comprobada en el paquete; falta verla reflejada en el informe web nuevo. |
| A07 | Hecho | `MLModelMetrics`: K-Means, diagnóstico de candidatos, `meets_quality_gate=false`, `is_experimental=true` | El clustering débil se reporta honestamente como exploratorio y no se presenta como predicción. |
| A08 | Hecho en datos | `InsightEvidence.csv` y Snowflake: 35 filas, sin huérfanos ni duplicados | La evidencia LLM es relacional y navegable desde el modelo; falta comprobar la interacción en el informe nuevo. |
| A09 | Hecho en paquete/Snowflake y modelo paralelo | `manifest.json`, `src/storage/schema.py`, dataset `a6be979b-d605-4b08-ba32-e45d0d2608a6` y Power BI mostrando 15 tablas | Las relaciones están declaradas, el esquema está limpio y el modelo paralelo expone `InsightEvidence`, `LLMInsights`, `DimRun` y el resto del contrato canónico. |
| A10 | Hecho como verificación de datos; informe original preservado | Refresh del modelo original conservó los aliases antiguos; el modelo paralelo se creó con `FACTNEWS`, `DIMDATE`, `DIMRUN`, `INSIGHTEVIDENCE`, `LLMINSIGHTS` y 10 tablas canónicas adicionales. KPI temporal `SUM(FACTNEWS[ARTICLE_COUNT]) = 50,00` antes y después de **Actualizar** | Se comprobó la diferencia entre el modelo antiguo y el paquete nuevo sin tocar visuales del informe original. El refresh del modelo paralelo cargó y mantuvo el valor real de Snowflake; la migración visual completa de las seis páginas queda deliberadamente pendiente. |
| A11 | Hecho | Snowflake activo contiene 50 noticias, 5 fuentes, `DimRun`, `FactSourceRun`, ML, LLM e historial válido | La remediación conservó cobertura, runs, fuente/run, ML, LLM y trazabilidad. |

## Limpieza de runs e historial

La corrida válida vigente es `RUN-20260717T015153Z-REPROC-d03e8749`. Las corridas anteriores fueron retiradas del historial activo y movidas a `data/runs/_quarantine/` para rollback local controlado; no se usan al regenerar paquetes. Snowflake fue respaldado antes de limpiarse en `PANAMA_NEWS_BACKUP_20260717T015510Z` y el esquema activo contiene únicamente el paquete canónico publicado.

## Comandos de verificación

```text
uv run python -m pytest -q        # 23 passed
uv run python scripts/validate_deliverable.py
```

Commit de la remediación: `240cc12` (`fix: close Power BI data contract audit`).
