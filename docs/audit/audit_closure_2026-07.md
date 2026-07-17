# Cierre de auditoría — 2026-07-17

## Estado

La remediación de datos y Snowflake está cerrada. Se ejecutó **Actualizar objetos visuales** en el informe Power BI Web sin modificar visuales ni layout. Después del refresh, el informe siguió mostrando `NEWS_COUNT`, `CRITICAL_ALERT_VALUE` y el esquema de fechas corto; por tanto el modelo semántico actual no absorbió el esquema nuevo. La publicación del informe Power BI todavía no está cerrada.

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
| A09 | Hecho en paquete/Snowflake; pendiente en Power BI | `manifest.json`, `src/storage/schema.py` y tipos/filas publicados; refresh visual ejecutado | Las relaciones están declaradas y el esquema está limpio, pero el refresh del modelo actual no incorporó `InsightEvidence`; no se modifica el dashboard para ocultar ese hecho. |
| A10 | Pendiente, sin cambios visuales | Antes y después del refresh la captura/árbol visual conserva `NEWS_COUNT`, `CRITICAL_ALERT_VALUE` y `DATE_KEY` | El refresh fue comprobado, pero no actualizó el esquema. No se considera hecho hasta que un modelo semántico nuevo o una migración de consultas confirme los campos canónicos sin editar el layout. |
| A11 | Hecho | Snowflake activo contiene 50 noticias, 5 fuentes, `DimRun`, `FactSourceRun`, ML, LLM e historial válido | La remediación conservó cobertura, runs, fuente/run, ML, LLM y trazabilidad. |

## Limpieza de runs e historial

La corrida válida vigente es `RUN-20260717T015153Z-REPROC-d03e8749`. Las corridas anteriores fueron retiradas del historial activo y movidas a `data/runs/_quarantine/` para rollback local controlado; no se usan al regenerar paquetes. Snowflake fue respaldado antes de limpiarse en `PANAMA_NEWS_BACKUP_20260717T015510Z` y el esquema activo contiene únicamente el paquete canónico publicado.

## Comandos de verificación

```text
uv run python -m pytest -q        # 23 passed
uv run python scripts/validate_deliverable.py
```

Commit de la remediación: `240cc12` (`fix: close Power BI data contract audit`).
