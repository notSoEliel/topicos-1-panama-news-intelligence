# Plan 008: Reprocesar datos, publicar y demostrar el cierre completo de la auditoría

> **Instrucciones del ejecutor**: ejecuta este plan solo cuando 001–007 estén
> DONE. Este es el gate final; no declares terminado por tests verdes solamente.
> Debes inspeccionar el reporte importado y explicar por qué se cerró cada ID
> A01–A11 y cada requisito del examen. Actualiza 008 al final.
>
> **Drift check (primero)**: `git diff --stat 9538541..HEAD -- src scripts tests docs data/powerbi data/runs`

## Estado

- **Prioridad**: P1
- **Esfuerzo**: L
- **Riesgo**: HIGH
- **Depende de**: 001–007
- **Categoría**: migration, acceptance, tests, docs
- **Planificado en**: commit `9538541`, 2026-07-16

## Por qué importa

Cambiar código no corrige las 50 filas ya publicadas ni prueba que Power BI use
el nuevo modelo. Además, la suite actual pasa pese a los defectos. Este plan
reprocesa la corrida inválida sin perder evidencia, reconstruye Snowflake,
refresca Power BI, ejecuta gates ampliados y produce una matriz de cierre que
explica cada conclusión con pruebas de datos, modelo y UI.

## Estado actual

- Publicado local/remoto: `RUN-20260716T235654Z-c52decf6`, 50 noticias,
  `ollama:gemma3:4b`; carece del contrato nuevo y contiene las anomalías.
- Existe un draft anterior de 49 noticias; no se publica ni se debe mezclar.
- `data/runs/` no está trackeado actualmente; solo el tema Power BI está
  trackeado dentro de `data/powerbi`. No añadir secretos ni caches por accidente.
- Baseline: 20 tests pasan y el validador antiguo pasa, demostrando que las
  nuevas aserciones son obligatorias.

## Comandos necesarios

| Propósito | Comando | Esperado |
|---|---|---|
| Suite | `PYTHONDONTWRITEBYTECODE=1 uv run python -m pytest -q` | todas pasan |
| Entregable | `PYTHONDONTWRITEBYTECODE=1 uv run python scripts/validate_deliverable.py` | cierre A01–A08 y A11 OK |
| Snowflake | `uv run python scripts/snowflake_healthcheck.py` | sesión configurada |
| Reproceso dry-run | `uv run python scripts/reprocess_archived_runs.py --all-invalid --plan` | lista corrida publicada inválida, no escribe |
| Evidencia UI | `uv run python scripts/validate_powerbi_evidence.py` | páginas/modelo/interacciones OK |
| Estado | `git status --short` | solo cambios intencionales |

## Alcance

**Dentro**:

- `scripts/reprocess_archived_runs.py` (crear)
- `tests/test_reprocess_archived_runs.py` (crear)
- `src/run_store.py` (solo metadata de supersesión/colección válida)
- `data/runs/` (runtime local, preservando archivos originales)
- `data/powerbi/` (regenerado; trackear solo artefactos según política vigente)
- Snowflake `SNOWFLAKE_LEARNING_DB.PANAMA_NEWS` y clon de backup de 006
- Informe/modelo v2 de Power BI
- `docs/audit/audit_closure_2026-07.md` (crear)
- `docs/powerbi/evidence/audit/`
- `scripts/validate_deliverable.py`
- `tests/test_semester_requirements.py`
- `plans/README.md`

**Fuera**:

- Borrar backup Snowflake, `.env`, datos raw originales o informe antiguo antes
  del cierre.
- Reescribir artículos o timestamps para mejorar métricas.
- Modificar `TE1-Parcial2`.
- Push/PR sin orden del operador.

## Flujo Git

- Rama: `powerbi-audit-remediation`.
- Commits sugeridos: `Reprocess invalid published analyses` y
  `Document Power BI audit closure`.
- Crear commit descriptivo solo si hay cambios trackeados y todos los gates
  pasan; no push.

## Pasos

### 1. Implementar reproceso preservando evidencia original

`scripts/reprocess_archived_runs.py` debe ser `--plan` por defecto y tener fases
separadas `--prepare-local` y `--publish-snowflake`:

1. Escanear solo manifests `status=published`, `mode=live scraping`.
2. Validar artículos con el contrato 001; listar invalid reasons sin mostrar
   texto completo ni credenciales.
3. En `--prepare-local`, leer los mismos artículos raw, retirar únicamente campos
   derivados de análisis/ML, ejecutar `enrich_articles` y `analyze_semantics`,
   conservar URL, artículo, fecha, fuente y cobertura, crear un nuevo run ID y
   dejarlo como draft con paquete local validado.
4. Validar completamente el nuevo `PipelineResult` sin cambiar el status del
   manifest viejo. `_collect_history` debe omitir con advertencia cualquier run
   histórico que no pase el contrato 001, aunque todavía diga `published`.
5. En `--publish-snowflake`, cargar el draft preparado y, solo después del
   commit remoto exitoso, marcar el manifest viejo como
   `superseded_invalid_contract` con razón y nuevo run ID.
6. Si publicación falla, el manifest viejo conserva `published` y el nuevo queda
   draft; no hay metadata que restaurar.

Permitir flags `--no-groq`/`--no-ollama`, pero para el cierre usar la
configuración actual mientras esté disponible. Nunca inventar scores ni
normalizar la corrida vieja en sitio.

**Verificar**: pruebas temporales demuestran dry-run read-only, conservación de
archivos, status antiguo intacto antes del commit remoto y exclusión explícita
de históricos inválidos en `_collect_history`.

### 2. Reprocesar y reconstruir el paquete local

Ejecutar primero dry-run. Revisar que solo identifique la corrida publicada
inválida; el draft no se toca. Luego `--prepare-local` con configuración de proveedor
actual. Confirmar:

- nueva corrida `live scraping`/reprocesada y publicable;
- 50 artículos esperados, salvo que el script documente una exclusión por dato
  raw inválido (cualquier diferencia requiere STOP y revisión);
- contrato, timezone, calendario, fact canónica, puente y métricas ML presentes;
- old run preservado y todavía publicado hasta que Snowflake acepte el reemplazo.

Ejecutar suite y validador antes de Snowflake.

### 3. Migrar/publicar Snowflake y verificar con SQL

Ejecutar 006 `--plan`, revisar diff y aplicar con confirmación/backup usando el
paquete local válido. Después ejecutar `--publish-snowflake`; solo su éxito
marca el run viejo como superseded. Guardar en cierre resultados no sensibles de:

```sql
SELECT COUNT(*) news, COUNT(DISTINCT pipeline_run_id) runs FROM PANAMA_NEWS.FACTNEWS;
SELECT COUNT_IF(score_scale <> 100 OR risk_contract_version <> 'risk-v2-0-100') invalid_contract FROM PANAMA_NEWS.FACTNEWS;
SELECT MIN(published_at_panama), MAX(published_at_panama) FROM PANAMA_NEWS.FACTNEWS;
SELECT COUNT(*) FROM PANAMA_NEWS.DIMDATE;
SELECT COUNT(*) links, COUNT(DISTINCT insight_id) insights FROM PANAMA_NEWS.INSIGHTEVIDENCE;
SELECT selected_k, silhouette_score, meets_quality_gate, is_experimental FROM PANAMA_NEWS.MLMODELMETRICS;
```

También comparar `INFORMATION_SCHEMA.COLUMNS` con el registro. Resultado
esperado: `invalid_contract=0`, offset Panamá correcto, 365 fechas para 2026,
links >0 y métricas/gate no nulos. El número de runs puede ser 1 si las corridas
inválidas fueron superseded; explicar la decisión en el cierre.

### 4. Refrescar Power BI y comprobar interacción/navegación

Refrescar `Model v2` desde Snowflake y abrir informe v2. Confirmar visualmente:

- ninguna visual vacía/error;
- filtros latest en páginas 1–5;
- selección cruzada en todas las páginas;
- insight→artículos en página 5;
- página 6 muestra run y cobertura correctos;
- navegación por las seis páginas;
- página 4 muestra justificación y silhouette bajo honestamente.

Actualizar capturas si los datos cambiaron. Solo después de inspección completa,
renombrar el informe viejo con sufijo `legacy-20260716` y promover v2 al nombre
canónico. No borrar legacy ni modelo viejo en este plan.

### 5. Ejecutar todos los gates finales

En este orden:

```bash
PYTHONDONTWRITEBYTECODE=1 uv run python -m pytest -q
PYTHONDONTWRITEBYTECODE=1 uv run python scripts/validate_deliverable.py
uv run python scripts/validate_powerbi_evidence.py
git status --short
```

El validador debe imprimir una línea OK por A01–A08/A11; no un único “paquete
válido”. Si algo falla, no marcar puntos parciales como DONE sin evidencia.

### 6. Crear el informe de cierre punto por punto

`docs/audit/audit_closure_2026-07.md` debe incluir:

- SHA/fecha, run ID actual, Snowflake schema y report/model names (sin secretos).
- Tabla A01–A11 copiada del índice con: cambio implementado, prueba/comando,
  resultado observado, screenshot/archivo y explicación “por qué demuestra el
  cierre”.
- Matriz de los cinco requisitos del examen y dónde se demuestran.
- Sección de ML con la frase obligatoria, K-Means, TF-IDF, selección de K,
  silhouette exacto, gate y limitación.
- Sección LLM: proveedor, análisis por noticia, consulta natural de Streamlit,
  resumen y evidencia puente.
- Limitaciones restantes reales; no declarar silhouette alto si no lo es.
- Bloque de resultado final de tests/validador/git status.

Un punto solo recibe `DONE` si su evidencia existe y fue observada. Actualizar
el índice; si todos están DONE, marcar 008 DONE.

### 7. Revisar Git y crear commit si corresponde

No agregar `.env`, caches, archivos runtime no previstos ni `TE1-Parcial2`.
Revisar diff completo. Si hay cambios trackeados y todos los gates pasan, crear
commit imperativo y descriptivo. Si no hay cambios, no crear commit vacío.

## Plan de pruebas

- Reproceso idempotente, dry-run, rollback y preservación.
- Todos los contratos 001–006 sobre paquete real.
- Refresh, seis páginas, dos interacciones/página, navegación y evidencia LLM.
- Pruebas existentes de cobertura 72h, DimRun, FactSourceRun, demo no publicado,
  LLM y ML siguen pasando.

## Criterios de terminado

- [ ] Corrida inválida preservada pero excluida/superseded; nueva corrida válida.
- [ ] Paquete y Snowflake satisfacen A01–A09/A11.
- [ ] Seis páginas satisfacen A10 y requisitos del examen.
- [ ] Reporte fue inspeccionado visualmente después del refresh.
- [ ] Cierre explica por qué está hecho cada punto, con evidencia concreta.
- [ ] Tests, validadores y git status revisados.
- [ ] Commit solo si correspondía; fila 008 e índice actualizados.

## Condiciones STOP

- El reproceso cambia cantidad/identidad de artículos sin explicación verificable.
- No puede crearse backup Snowflake o se perdería historial remoto.
- Power BI no refresca, guarda o permite inspección completa.
- Algún punto solo puede “cerrarse” ocultando ML/LLM o una limitación.
- Tests/validador fallan dos veces tras corrección razonable.
- Aparece un secreto en output/captura/diff.

## Notas de mantenimiento

Conservar el closure report como evidencia del examen. La limpieza de backups,
legacy reports o runs superseded es una tarea posterior y requiere autorización
explícita; no forma parte de “terminar” la auditoría.
