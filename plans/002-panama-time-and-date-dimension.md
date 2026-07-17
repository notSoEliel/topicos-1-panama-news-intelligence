# Plan 002: Corregir el tiempo de Panamá y generar una dimensión fecha completa

> **Instrucciones del ejecutor**: ejecuta 001 primero. No publiques Snowflake en
> este plan. Al terminar, actualiza la fila 002 del índice.
>
> **Drift check (primero)**: `git diff --stat 9538541..HEAD -- src/normalize.py src/powerbi/export.py docs/reference/data_contracts.md docs/powerbi tests scripts/validate_deliverable.py`
> Si el parseo actual ya no coincide con los extractos, detente y revalida el
> diseño temporal antes de editar.

## Estado

- **Prioridad**: P1
- **Esfuerzo**: M
- **Riesgo**: HIGH
- **Depende de**: `plans/001-risk-score-contract.md`
- **Categoría**: bug, data-model, tests
- **Planificado en**: commit `9538541`, 2026-07-16

## Por qué importa

`normalize_article` sí convierte a Panamá, pero el exportador vuelve a parsear
esa columna con `utc=True`, la transforma a `+00:00` y deriva de ahí `date_key`.
Una noticia entre 00:00 y 04:59 UTC puede caer en el día equivocado. Además,
`DimDate` solo cubre tres días y usa nombres de meses en inglés, por lo que no
sirve como calendario analítico completo.

## Estado actual

```python
# src/powerbi/export.py:153-162, 187-190
return pd.to_datetime(values, format="mixed", errors="coerce", utc=True)
fact["published_at_panama"] = _parse_datetime_column(...)
fact["date_key"] = pd.to_numeric(
    fact["published_at_panama"].dt.strftime("%Y%m%d"), errors="coerce"
).astype("Int64")
```

`src/normalize.py:99-100` ya produce UTC y `astimezone(PANAMA_TZ)`. En el corte
actual, ambas columnas terminan `+0000`; `DimDate` tiene 3 filas y columnas
`date_key,date,year,quarter,month,month_name,week,day`.

## Comandos necesarios

| Propósito | Comando | Esperado |
|---|---|---|
| Pruebas temporales | `uv run python -m pytest -q tests/test_powerbi_temporal_contract.py` | todas pasan |
| Validador | `uv run python scripts/validate_deliverable.py` | exit 0 tras regeneración temporal en fixture |
| Regresión | `uv run python -m pytest -q` | todas pasan |

## Alcance

**Dentro**:

- `src/powerbi/export.py`
- `docs/reference/data_contracts.md`
- `docs/powerbi/modelo_estrella.md`
- `scripts/validate_deliverable.py`
- `tests/test_powerbi_temporal_contract.py` (crear)

**Fuera**:

- Cambiar la extracción en `src/normalize.py`, salvo que una prueba demuestre
  que su conversión actual es incorrecta.
- Migrar tipos Snowflake existentes; plan 006.
- Modificar páginas Power BI; plan 007.

## Flujo Git

- Rama: `powerbi-audit-remediation`.
- Commit sugerido: `Correct Panama timestamps and the date dimension`.
- No hacer push.

## Pasos

### 1. Separar parseo UTC y parseo local

En `src/powerbi/export.py`, usar `ZoneInfo("America/Panama")` y reemplazar el
helper genérico por funciones explícitas:

- UTC: parsear como instante y convertir a UTC.
- Panamá: tomar `published_at_utc` como fuente canónica cuando exista y
  convertir el instante a `America/Panama`; si solo existe el valor local con
  offset, respetarlo y convertirlo a Panamá.
- Serializar con `Timestamp.isoformat()` para conservar `+00:00` y `-05:00`.
- Derivar `date_key` del valor local antes de convertirlo a texto.
- No usar `utc=True` como resultado final de la columna Panamá.

`published_at_utc` y `published_at_panama` deben representar el mismo instante;
la diferencia visible debe ser exactamente cinco horas durante todo el año
(Panamá no usa horario de verano).

**Verificar**: fixture `2026-07-16T02:30:00+00:00` → Panamá
`2026-07-15T21:30:00-05:00` y `date_key=20260715`.

### 2. Construir `DimDate` como calendario anual continuo

Hacer que `_dimensions` reciba las fechas de `fact_history`, no solo el último
corte. Generar desde el 1 de enero del año mínimo hasta el 31 de diciembre del
año máximo entre datos y snapshot. Para 2026 deben resultar 365 filas.

Añadir y ordenar exactamente:

`date_key`, `date`, `year`, `quarter`, `month`, `month_name`, `year_month`,
`month_sort`, `week`, `day`, `day_of_week`, `day_name`, `is_weekend`.

- `month_name` y `day_name` se generan con mapas españoles controlados, no con
  locale del sistema.
- `day_of_week`: lunes=1 … domingo=7.
- `month_sort`: entero `YYYYMM`; `year_month`: texto `YYYY-MM`.
- `is_weekend`: booleano sábado/domingo.

**Verificar**: la fixture 2026 contiene 365 claves únicas, sin saltos; enero y
lunes aparecen en español; todos los `FactNews.date_key` pertenecen a `DimDate`.

### 3. Reforzar validador y contrato

Actualizar contrato y modelo estrella. En `validate_deliverable.py`, comprobar:

- offsets `+00:00`/`-05:00` y equivalencia de instantes;
- `date_key` igual al día Panamá;
- calendario continuo, nombres españoles, unicidad y cobertura;
- tipos de CSV parseables sin nulos en filas publicadas.

No validar solo cantidad fija de 365: soportar años bisiestos y varios años.

**Verificar**: alterar una fixture para usar UTC como Panamá debe producir un
error descriptivo del validador.

## Plan de pruebas

Cubrir: medianoche UTC, fin de año, 2028 bisiesto, input local con `-05:00`,
fallback desde UTC, fecha inválida, calendario sin huecos y nombres españoles.

## Criterios de terminado

- [ ] Panamá siempre termina `-05:00` para filas válidas.
- [ ] `date_key` se calcula en tiempo Panamá.
- [ ] Calendario anual continuo con todas las columnas solicitadas.
- [ ] Tests focales y suite completa pasan.
- [ ] Validador detecta regresiones de zona y calendario.
- [ ] Solo cambió el alcance y la fila 002.

## Condiciones STOP

- Se descubren timestamps sin offset cuyo origen no permite saber la zona.
- Corregir exige reinterpretar fechas históricas sin evidencia.
- El calendario rompe claves existentes o crea duplicados.
- Falla dos veces la verificación de equivalencia de instantes.

## Notas de mantenimiento

En Power BI, ordenar `month_name` por `month` y `year_month` por `month_sort`.
La migración a `TIMESTAMP_TZ`/`DATE` se ejecuta en 006.
