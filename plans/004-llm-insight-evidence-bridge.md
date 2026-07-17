# Plan 004: Normalizar la evidencia LLM con `InsightEvidence`

> **Instrucciones del ejecutor**: completa 003. No uses relaciones bidireccionales
> para “hacer que funcione”; la interacción se resolverá con una medida DAX
> controlada. Actualiza la fila 004.
>
> **Drift check (primero)**: `git diff --stat 9538541..HEAD -- src/powerbi/export.py src/storage/snowflake.py scripts/validate_deliverable.py tests docs/powerbi`

## Estado

- **Prioridad**: P1
- **Esfuerzo**: M
- **Riesgo**: MED
- **Depende de**: 003
- **Categoría**: data-model, feature, tests
- **Planificado en**: commit `9538541`, 2026-07-16

## Por qué importa

Las cinco claves de evidencia se repiten hoy como una cadena separada por
comas en cada una de las siete filas de `LLMInsights`. Power BI no puede validar
integridad, contar evidencia ni seleccionar un insight y mostrar sus artículos
de forma relacional. Una tabla puente conserva el modelo y hace demostrable el
uso del LLM.

## Estado actual

```python
# src/powerbi/export.py:379-430
evidence_keys = [...]
...
"evidence_count": len(evidence_keys),
"evidence_article_keys": ", ".join(evidence_keys),
```

No existe `insight_id`; `TABLES` en `src/storage/snowflake.py:18-22` y
`EXPECTED_TABLES` en el validador tampoco incluyen tabla puente.

## Comandos necesarios

| Propósito | Comando | Esperado |
|---|---|---|
| Puente | `uv run python -m pytest -q tests/test_llm_evidence_model.py` | todas pasan |
| Paquete | `uv run python scripts/validate_deliverable.py` | exit 0 con tabla nueva |
| Regresión | `uv run python -m pytest -q` | todas pasan |

## Alcance

**Dentro**:

- `src/powerbi/export.py`
- `src/storage/snowflake.py`
- `scripts/validate_deliverable.py`
- `tests/test_llm_evidence_model.py` (crear)
- `tests/test_semester_requirements.py`
- `docs/powerbi/modelo_estrella.md`
- `docs/powerbi/medidas.dax`
- `docs/powerbi/README.md`
- `docs/reference/data_contracts.md`

**Fuera**:

- Cambiar cómo el LLM redacta resúmenes.
- Añadir texto/título/fuente duplicados a la tabla puente.
- Crear rutas de filtro ambiguas o relaciones many-to-many directas.

## Flujo Git

- Rama: `powerbi-audit-remediation`.
- Commit: `Normalize LLM insight evidence`.
- No push.

## Pasos

### 1. Dar identidad estable a cada insight

Reemplazar `_llm_insights_table` por `_llm_insight_tables` que devuelva dos
frames. `LLMInsights` conserva sus columnas descriptivas, elimina
`evidence_article_keys` y añade `insight_id`, calculado de forma estable con
`run_id + insight_type + ordinal`; no usar título solamente porque puede
cambiar o repetirse. `evidence_count` debe igualar filas puente distintas.

**Verificar**: siete insights producen siete IDs no vacíos y únicos; dos
ejecuciones con los mismos inputs producen los mismos IDs.

### 2. Crear `InsightEvidence`

Una fila por vínculo, con columnas exactas:

- `insight_id`
- `article_key`
- `pipeline_run_id`
- `evidence_rank`

Eliminar duplicados por `(insight_id, article_key, pipeline_run_id)`. Cada clave
de artículo debe existir en el `FactNews` del mismo run; si una clave del LLM no
existe, fallar la construcción del paquete, no descartarla silenciosamente.

Añadir tabla a CSV, workbook, manifest, `TABLES` y `EXPECTED_TABLES`.

**Verificar**: conjunto de `InsightEvidence.article_key` es subconjunto de
`FactNews.article_key`; counts por insight coinciden con `evidence_count`.

### 3. Declarar relaciones sin ambigüedad

Añadir al manifest/modelo:

- `LLMInsights[insight_id]` 1:* `InsightEvidence[insight_id]`.
- `FactNews[article_key]` 1:* `InsightEvidence[article_key]`.

Ambas con filtro simple desde el lado 1. No conectar `pipeline_run_id` de la
tabla puente a `DimRun` porque crearía una ruta alternativa; se conserva como
atributo de trazabilidad y se valida por código.

Añadir DAX para filtrar una tabla de artículos sin hacer bidireccional el modelo:

```DAX
Articulo es evidencia seleccionada =
VAR Articulo = SELECTEDVALUE(FactNews[article_key])
VAR Evidencias =
    CALCULATETABLE(
        VALUES(InsightEvidence[article_key]),
        REMOVEFILTERS(FactNews)
    )
RETURN
IF(
    NOT ISBLANK(Articulo)
        && CONTAINS(Evidencias, InsightEvidence[article_key], Articulo),
    1,
    0
)
```

En página 5, el visual de artículos usará esta medida como filtro `= 1`.

**Verificar**: prueba estructural del manifest y test DAX/documental; la
interacción visual se demuestra en 007.

## Plan de pruebas

Cubrir IDs estables, duplicados, clave huérfana, insight sin evidencia, counts,
workbook, manifest y tablas Snowflake esperadas.

## Criterios de terminado

- [ ] No existe evidencia concatenada en `LLMInsights`.
- [ ] Tabla puente normalizada y sin claves huérfanas.
- [ ] Relaciones 1:* simples y documentadas.
- [ ] Medida DAX de evidencia incluida.
- [ ] Tests, validador y suite pasan.
- [ ] Solo cambió alcance + fila 004.

## Condiciones STOP

- `FactNews.article_key` no es única en el corte actual.
- Resolver la interacción exige una relación bidireccional/ambigua.
- La evidencia generada contiene claves no recuperables en el run.

## Notas de mantenimiento

Si luego cada insight usa evidencia diferente, el contrato ya lo soporta; no
volver a serializar listas en texto.
