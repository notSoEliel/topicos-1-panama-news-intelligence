# Plan 003: Canonizar `FactNews` y fijar la semántica de riesgo y alertas

> **Instrucciones del ejecutor**: completa 001 y 002. Este plan cambia el
> contrato del paquete; actualiza código, DAX, documentación y pruebas en el
> mismo commit. No regeneres/publices datos todavía. Actualiza la fila 003.
>
> **Drift check (primero)**: `git diff --stat 9538541..HEAD -- src/powerbi/export.py docs/powerbi docs/reference/data_contracts.md tests scripts/validate_deliverable.py`

## Estado

- **Prioridad**: P1
- **Esfuerzo**: M
- **Riesgo**: HIGH
- **Depende de**: 001, 002
- **Categoría**: data-model, tech-debt, tests, docs
- **Planificado en**: commit `9538541`, 2026-07-16

## Por qué importa

El exportador materializa varias copias del mismo hecho. Dos medidas pueden
usar columnas distintas y divergir, y nombres como “alerta crítica” mezclan
criticidad con prioridad operativa. Un modelo estrella defendible necesita una
columna canónica por concepto y etiquetas en dimensiones, no repetidas en la
tabla de hechos.

## Estado actual

`src/powerbi/export.py:229-256` crea `article_count` y luego `news_count`,
`risk_score` y `risk_index`, cuatro variantes de alerta, dos de sentimiento
negativo y dos de completitud. También duplica etiquetas de dimensiones en
`source_name`, `category_name`, `sentiment_name`, `criticality_name` y
`analysis_provider`.

`tests/test_semester_requirements.py:135-142` exige algunos de esos alias, por
lo que la suite actual protege el defecto. `docs/powerbi/medidas.dax:69-73` suma
`negative_sentiment_value` en lugar de filtrar la dimensión.

## Comandos necesarios

| Propósito | Comando | Esperado |
|---|---|---|
| Contrato Fact | `uv run python -m pytest -q tests/test_powerbi_fact_contract.py` | todas pasan |
| Validador | `uv run python scripts/validate_deliverable.py` | exit 0 con paquete nuevo |
| Regresión | `uv run python -m pytest -q` | todas pasan |

## Alcance

**Dentro**:

- `src/powerbi/export.py`
- `docs/reference/data_contracts.md`
- `docs/powerbi/modelo_estrella.md`
- `docs/powerbi/kpi_catalog.md`
- `docs/powerbi/medidas.dax`
- `docs/powerbi/entrega_y_refresco.md`
- `tests/test_semester_requirements.py`
- `tests/test_powerbi_fact_contract.py` (crear)
- `scripts/validate_deliverable.py`

**Fuera**:

- Cambiar pesos o umbrales de riesgo.
- Eliminar claves naturales de dimensiones porque coincidan con sus etiquetas;
  `category_key=Seguridad` y `category=Seguridad` en `DimCategory` es válido en
  este proyecto pequeño. Lo incorrecto es repetir la etiqueta en `FactNews`.
- Cambiar el clustering o evidencia LLM.

## Flujo Git

- Rama: `powerbi-audit-remediation`.
- Commit: `Canonicalize Power BI facts and alert semantics`.
- No push.

## Pasos

### 1. Definir la lista canónica de `FactNews`

Conservar claves, atributos propios de la observación y señales atómicas. Para
los pares auditados conservar solamente:

- `article_count`; eliminar `news_count`.
- `risk_score`; eliminar `risk_index`.
- `alert_priority`, `has_priority_alert`, `requires_human_review`; eliminar
  `has_critical_alert`, `critical_alert`, `critical_alert_value`.
- `sentiment_key`/`sentiment_score`; eliminar `negative_sentiment` y
  `negative_sentiment_value` (se derivan en DAX).
- `extraction_completeness`; eliminar `extraction_quality`.

Eliminar también `source_name`, `category_name`, `sentiment_name`,
`criticality_name` y `analysis_provider` de la fact; esas etiquetas viven en
sus dimensiones. Tras 002, eliminar el timestamp ambiguo `published_at` de la
fact y conservar `published_at_utc` y `published_at_panama`.

Definir `FACT_NEWS_COLUMNS` como constante única usada tanto para frame vacío
como para selección final; no mantener dos listas manuales divergentes.

**Verificar**: test compara columnas exactas y confirma que el conjunto
`FORBIDDEN_FACT_ALIASES` no intersecta `FactNews.columns`.

### 2. Fijar y documentar las invariantes semánticas

Documentar y comprobar:

- `risk_score`: 0–100 calculado por fórmula local.
- `criticality_key`: banda descriptiva del score (`bajo`, `moderado`, `alto`,
  `critico`); no es una orden operativa.
- `alert_priority`: `P1`, `P2`, `P3`, `informativa`; es el indicador primario de
  acción.
- `has_priority_alert`: verdadero exactamente para P1/P2.
- `requires_human_review`: verdadero exactamente para P1/P2 en esta versión;
  no significa que la revisión ya ocurrió.

Renombrar visuales/documentos de “Noticias críticas” a “Alertas prioritarias
P1/P2” cuando cuentan prioridad. Mantener “criticidad” solo para distribución
por bandas.

**Verificar**: fixtures con cada prioridad satisfacen las equivalencias; una
fila contradictoria falla el validador.

### 3. Migrar DAX y pruebas

Actualizar medidas:

```DAX
Total Noticias = SUM(FactNews[article_count])

Noticias Negativas =
CALCULATE(
    [Total Noticias],
    DimSentiment[sentiment] = "negativo"
)

Alertas Prioritarias P1 P2 =
CALCULATE(
    [Total Noticias],
    DimAlertPriority[alert_priority] IN {"P1", "P2"}
)
```

No usar columnas eliminadas. Reescribir tests viejos que las exigían para que
ahora las prohíban. Extender `validate_deliverable.py` con lista negativa e
invariantes.

**Verificar**: `rg -n "news_count|risk_index|has_critical_alert|critical_alert_value|negative_sentiment_value|extraction_quality" src/powerbi docs/powerbi tests scripts/validate_deliverable.py` → solo aparecen en la lista explícita de campos prohibidos o notas de migración, nunca en medidas/exportación.

## Plan de pruebas

Probar frame vacío y poblado, columnas exactas, aliases ausentes, claves hacia
dimensiones, cuatro prioridades, contradicciones y DAX sin referencias rotas.

## Criterios de terminado

- [ ] Una columna canónica por cada concepto auditado.
- [ ] Etiquetas dimensionales ausentes de `FactNews`.
- [ ] Invariantes prioridad/alerta/revisión verificadas.
- [ ] DAX y catálogo usan nombres semánticamente correctos.
- [ ] Tests y validador pasan.
- [ ] Solo cambió alcance + fila 003.

## Condiciones STOP

- Un consumidor real no documentado depende de un alias eliminado.
- La lógica existente produce P1/P2 sin `requires_human_review` y corregirla
  exigiría redefinir negocio.
- Se requiere relacionar entre sí dimensiones por tener etiquetas iguales.

## Notas de mantenimiento

Si en el futuro existe un workflow de revisión, añadir estado/fecha/revisor en
una tabla de hechos de revisión; no sobrecargar `requires_human_review`.
