# Plan 006: Tipar Snowflake y verificar el modelo estrella sin rutas ambiguas

> **Instrucciones del ejecutor**: completa 002–005. En este plan implementa y
> prueba el registro/migrador, pero ejecuta solo su modo read-only `--plan`
> contra Snowflake. La aplicación remota espera al paquete reprocesado de 008,
> donde deberá crear un clon de respaldo; si el clon falla, STOP. Actualiza 006.
>
> **Drift check (primero)**: `git diff --stat 9538541..HEAD -- src/storage src/powerbi/export.py scripts tests docs/powerbi data/powerbi/manifest.json`

## Estado

- **Prioridad**: P1
- **Esfuerzo**: L
- **Riesgo**: HIGH
- **Depende de**: 002, 003, 004, 005
- **Categoría**: migration, data-model, tests
- **Planificado en**: commit `9538541`, 2026-07-16

## Por qué importa

El repositorio infiere DDL desde un CSV leído por pandas. Cualquier timestamp
llega como `object` y termina `VARCHAR`; además, una tabla existente nunca cambia
de tipo porque `_ensure_table` solo agrega columnas. Un modelo estrella correcto
en documentos no basta: Snowflake y Power BI deben tener tipos, cardinalidades y
direcciones verificables.

## Estado actual

```python
# src/storage/snowflake.py:146-178
columns = ", ".join(... self._snowflake_type(series) ...)
CREATE TABLE IF NOT EXISTS ...
...
if bool -> BOOLEAN; integer -> NUMBER; float -> FLOAT; else -> VARCHAR
```

`MODEL_RELATIONSHIPS` ya declara 11 relaciones dimensión→hecho, pero no incluye
`InsightEvidence`, no registra cardinalidad/dirección y el validador solo exige
“al menos 10”. El modelo web anterior debe considerarse no verificado.

## Comandos necesarios

| Propósito | Comando | Esperado |
|---|---|---|
| Storage | `uv run python -m pytest -q tests/test_snowflake_storage.py tests/test_star_schema_contract.py` | todas pasan |
| Plan de migración | `uv run python scripts/migrate_snowflake_schema.py --plan` | lista cambios, no escribe |
| Salud | `uv run python scripts/snowflake_healthcheck.py` | sesión correcta, sin secretos |
| Regresión | `uv run python -m pytest -q` | todas pasan |

## Alcance

**Dentro**:

- `src/storage/schema.py` (crear)
- `src/storage/snowflake.py`
- `src/powerbi/export.py`
- `scripts/migrate_snowflake_schema.py` (crear)
- `scripts/snowflake_init.sql`
- `scripts/validate_deliverable.py`
- `tests/test_snowflake_storage.py`
- `tests/test_star_schema_contract.py` (crear)
- `docs/powerbi/modelo_estrella.md`
- `docs/powerbi/README.md`
- `docs/snowflake_stage1.md`

**Fuera**:

- Credenciales `.env`, warehouse/tamaño o políticas de cuenta.
- Construcción visual del informe; plan 007.
- Borrar el esquema de respaldo en el mismo plan.

## Flujo Git

- Rama: `powerbi-audit-remediation`.
- Commits sugeridos: `Define the Snowflake table schema` y
  `Add a guarded Snowflake schema migration`.
- No push.

## Pasos

### 1. Crear un registro explícito de tablas y tipos

En `src/storage/schema.py`, definir orden de tablas, columnas y tipo Snowflake.
Como mínimo:

- `DimDate.date_key NUMBER`, `DimDate.date DATE`, campos de orden NUMBER,
  `is_weekend BOOLEAN`.
- `published_at_utc`, `published_at_panama`, `generated_at_utc`,
  `latest_article_at_utc`, `oldest_article_at_utc` como `TIMESTAMP_TZ`.
- claves/contadores NUMBER o VARCHAR según contrato; scores `FLOAT`/`NUMBER`;
  flags `BOOLEAN`.
- Todas las tablas canónicas, incluido `InsightEvidence`.

Implementar `prepare_frame(table, frame)` que convierte pandas según el registro
y falla ante columna desconocida/faltante. `_ensure_table` usa DDL del registro,
no `_snowflake_type`. Si `DESC TABLE` difiere, el publisher debe detenerse con
mensaje que indique ejecutar la migración, nunca escribir en tipo incorrecto.

**Verificar**: tests de DDL comprueban timestamps, fecha, booleans y números;
una columna `VARCHAR` donde se espera `TIMESTAMP_TZ` bloquea publicación.

### 2. Enriquecer y validar el manifiesto estrella

Cada relación debe incluir `cardinality: "one-to-many"` y
`cross_filter: "single"`. Añadir las dos relaciones de 004. Validar:

- unicidad/no nulos en cada lado 1;
- claves de fact subconjunto de dimensión;
- `FactNews.article_key` única en el corte;
- sin más de una ruta activa entre dos tablas;
- `FactNewsHistory` no forma parte del modelo ejecutivo (se publica para
  auditoría, pero se omite/oculta en Power BI).

Documentar granularidad de `FactNews`, `FactSourceRun`, `InsightEvidence`,
`LLMInsights`, `MLModelMetrics` y `DimRun`.

**Verificar**: test construye grafo del manifest y falla con ruta ambigua,
duplicado del lado 1 o filtro bidireccional.

### 3. Crear una migración remota segura sin aplicarla aún

`scripts/migrate_snowflake_schema.py` debe ser read-only por defecto.

- `--plan`: compara `INFORMATION_SCHEMA.COLUMNS` con el registro, imprime diff
  sin valores ni credenciales.
- `--apply --confirm-database SNOWFLAKE_LEARNING_DB`: antes de cambiar nada,
  crea un clon con nombre `PANAMA_NEWS_AUDIT_BACKUP_<UTCSTAMP>`.
- Si no puede clonar, STOP sin `DROP`, `TRUNCATE` ni alteraciones.
- Después del clon, reconstruye tablas canónicas desde el paquete local ya
  validado, verifica row counts/constraints y deja el backup intacto.
- Toda excepción debe hacer rollback cuando Snowflake lo permita y reportar la
  tabla exacta.

No incluir contraseña en argumentos/logs. Requerir que `validate_deliverable.py`
pase antes de permitir `--apply`. En este plan ejecutar únicamente `--plan`; el
`--apply` real pertenece a 008 porque el corte actual aún debe reprocesarse.

**Verificar**: pruebas mock aseguran que CLONE ocurre antes de cualquier cambio,
confirmación incorrecta bloquea y modo plan nunca ejecuta DDL mutante.

### 4. Preparar las consultas y comprobar el diff read-only

El migrador debe preparar para 008 estas consultas posteriores a la aplicación
y, en 006, limitarse a comparar el esquema actual (sin imprimir secretos):

```sql
SELECT TABLE_NAME, COLUMN_NAME, DATA_TYPE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_SCHEMA = 'PANAMA_NEWS'
ORDER BY TABLE_NAME, ORDINAL_POSITION;

SELECT COUNT(*) AS NEWS, COUNT(DISTINCT PIPELINE_RUN_ID) AS RUNS
FROM PANAMA_NEWS.FACTNEWS;
```

El script debe poder comparar el primer resultado con el registro y el segundo
con manifest. En 006, verificar que `--plan` detecta el drift actual sin emitir
DDL mutante; los resultados post-migración se guardan en 008.

## Plan de pruebas

Registro completo, conversión pandas, DDL, mismatch, confirmación, orden del
backup, rollback, manifest grafo, cardinalidades y claves huérfanas.

## Criterios de terminado

- [ ] Ningún tipo depende de inferencia de CSV.
- [ ] Publisher bloquea drift de esquema.
- [ ] Manifest declara cardinalidad/dirección y no tiene rutas ambiguas.
- [ ] Migración tiene plan, confirmación y clon previo.
- [ ] `--plan` reporta el drift remoto sin mutar Snowflake.
- [ ] La ruta `--apply` está cubierta por mocks y exige backup/confirmación; su
  ejecución real queda bloqueada hasta 008.
- [ ] Tests/suite/healthcheck pasan; fila 006 actualizada.

## Condiciones STOP

- No hay permiso para clonar el esquema.
- El paquete local no pasa validación.
- Snowflake contiene historial que no existe localmente y sería perdido; exportar
  o acordar una estrategia antes de reconstruir.
- Aparece una ruta ambigua necesaria para un visual.
- Cualquier output revela credenciales.

## Notas de mantenimiento

Todo cambio futuro de columna debe actualizar primero el registro y tener una
migración. El backup solo se elimina después de la aceptación del plan 008 y
con autorización separada.
