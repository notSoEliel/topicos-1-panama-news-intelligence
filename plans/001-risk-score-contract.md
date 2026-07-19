# Plan 001: Imponer un contrato único y validado de puntuaciones 0–100

> **Instrucciones del ejecutor**: sigue cada paso y no publiques datos durante
> este plan. Ejecuta cada verificación. Si ocurre una condición STOP, detente y
> reporta; no normalices valores ambiguos por intuición. Al terminar, actualiza
> la fila 001 de `plans/README.md`.
>
> **Drift check (primero)**: `git diff --stat 9538541..HEAD -- src/analysis src/pipeline.py docs/reference/data_contracts.md tests`
> Si los símbolos/extractos ya no coinciden, compara el comportamiento antes de
> continuar y trata una incompatibilidad como STOP.

## Estado

- **Prioridad**: P1
- **Esfuerzo**: M
- **Riesgo**: HIGH
- **Depende de**: ninguno
- **Categoría**: bug, tests, data-contract
- **Planificado en**: commit `9538541`, 2026-07-16

## Por qué importa

El corte publicado mezcla componentes como `0.1` y `0.6` con otros de hasta
`95`. Aunque todos caben numéricamente entre 0 y 100, no hay forma de saber si
los primeros significan 0.1/100 o 10/100. Como `compose_risk` usa esos números
directamente, una escala ambigua altera riesgo, criticidad, prioridad y revisión
humana. La solución correcta es exigir un contrato declarado, rechazar payloads
ambiguos y reprocesar, no multiplicar silenciosamente.

## Estado actual

- `src/analysis/llm.py:296-315` pide valores 0–100, pero no pide versión ni
  escala en el JSON.
- `src/analysis/llm.py:355-394` convierte con `_float` y conserva los componentes
  sin validarlos; `_float` en líneas 405–409 acepta cualquier número.
- `src/analysis/risk.py:6-20` limita al calcular riesgo, por lo que un componente
  `0.6` queda como 0.6, no como 60.
- `src/analysis/heuristics.py:50-77` ya produce componentes 0–100 y puede ser el
  fallback seguro.
- `src/analysis/llm.py:27` usa `CACHE_VERSION = "analysis-v2"`; caches anteriores
  pueden reinyectar el defecto.
- `src/pipeline.py:200-210` no tiene gate de escalas/contrato.

Extracto crítico actual:

```python
# src/analysis/llm.py:366-370
severity = _float(parsed.get("severity_score"), fallback.get("severity_score", 0))
urgency = _float(parsed.get("urgency_score"), fallback.get("urgency_score", 0))
relevance = _float(parsed.get("panama_relevance_score"), fallback.get("panama_relevance_score", 0))
scope = _float(parsed.get("affected_scope_score"), fallback.get("affected_scope_score", 0))
risk_score = compose_risk(severity, urgency, relevance, scope, fallback.get("novelty_score", 50))
```

## Comandos necesarios

| Propósito | Comando | Resultado esperado |
|---|---|---|
| Pruebas focales | `uv run python -m pytest -q tests/test_analysis_contracts.py` | todas pasan |
| Regresión | `uv run python -m pytest -q` | todas pasan |
| Compilación | `uv run python -m compileall -q src main.py` | exit 0 |

## Alcance

**Dentro del alcance**:

- `src/analysis/contracts.py` (crear)
- `src/analysis/heuristics.py`
- `src/analysis/llm.py`
- `src/analysis/risk.py`
- `src/pipeline.py`
- `docs/reference/data_contracts.md`
- `tests/test_analysis_contracts.py` (crear)

**Fuera del alcance**:

- Regenerar `data/`, publicar Snowflake o refrescar Power BI; eso ocurre en 008.
- Cambiar pesos/umbrales de riesgo; este plan valida unidades, no redefine el
  modelo de negocio.
- Convertir automáticamente 0–1 a 0–100.

## Flujo Git

- Rama: `powerbi-audit-remediation`, creada desde `snowflake-integracion`.
- Commit sugerido: `Enforce the risk score contract`.
- No hacer push.

## Pasos

### 1. Crear el contrato central

Crear `src/analysis/contracts.py` con:

- `RISK_CONTRACT_VERSION = "risk-v2-0-100"`.
- `RISK_SCORE_SCALE = 100`.
- `RISK_COMPONENTS` con los cuatro campos auditados.
- `AnalysisContractError(ValueError)`.
- `validate_risk_payload(payload, require_declared_scale=True) -> dict` que:
  rechace booleanos, ausencias, strings vacíos, NaN/infinito, valores fuera de
  `[0,100]`, `score_scale != 100` o versión distinta; devuelva floats finitos.
- `validate_risk_frame(df) -> tuple[bool, list[str]]` para el gate de publicación.

No usar tolerancias ni heurísticas tipo “si todo es <=1, multiplicar por 100”.

**Verificar**: `uv run python -m pytest -q tests/test_analysis_contracts.py -k validator` → casos válidos pasan y casos ambiguos lanzan `AnalysisContractError`.

### 2. Hacer que todos los productores declaren el contrato

En `heuristic_analyze`, añadir `risk_contract_version` y `score_scale`. En el
prompt LLM exigir exactamente esos dos campos además de los existentes. En
`_merge_analysis`, validar el payload antes de calcular `risk_score`; ignorar el
`risk_score` y la `criticality` enviados por el proveedor como ya hace la lógica
local. Un payload inválido debe lanzar y activar el fallback existente de
Groq→Ollama→heurística.

Cambiar `CACHE_VERSION` a `analysis-v3-risk-contract` y hacer que
`_read_cached_analysis` descarte cualquier cache cuyo contrato no valide.

**Verificar**: `uv run python -m pytest -q tests/test_analysis_contracts.py -k "provider or cache or fallback"` → un payload 0–1 no llega al resultado y termina en fallback contractual.

### 3. Bloquear publicación de frames inválidos

Extender `_validate_result` en `src/pipeline.py` con checks nombrados
`risk_contract_version`, `risk_score_scale` y `risk_components_in_range`. Los
tres deben participar en `publishable`. Mantener los gates existentes.

Documentar en `docs/reference/data_contracts.md` la unidad, versión, rechazo de
ambigüedad y que `risk_score` se recompone localmente.

**Verificar**: `uv run python -m pytest -q tests/test_analysis_contracts.py -k publication_gate` → una sola fila sin versión o con escala 1 hace `publishable=False`.

## Plan de pruebas

`tests/test_analysis_contracts.py` debe cubrir: límites 0 y 100; decimales
legítimos declarados en escala 100; escala 1; escala ausente; NaN; infinito;
valor 101; bool; payload parcial; fallback; cache v2; y gate de DataFrame.
Modelar estilo `unittest` según `tests/test_semester_requirements.py`.

## Criterios de terminado

- [ ] No existe ruta Groq/Ollama que salte `validate_risk_payload`.
- [ ] No hay normalización silenciosa 0–1→0–100.
- [ ] Fallback y resultados LLM llevan versión y escala.
- [ ] Un frame inválido no es publicable.
- [ ] Pruebas focales, suite completa y compileall pasan.
- [ ] Solo cambiaron archivos dentro del alcance y la fila 001 del índice.

## Condiciones STOP

- El proveedor no puede devolver JSON con los dos campos nuevos tras dos
  intentos controlados: detenerse; no relajar el contrato.
- El cambio exigiría modificar pesos o umbrales de `compose_risk`.
- El fallback heurístico deja de producir todos los componentes.
- Una prueba falla dos veces por una incompatibilidad no prevista.

## Notas de mantenimiento

Toda modificación futura de escala debe crear una nueva versión contractual y
una migración explícita. Nunca reutilizar `risk-v2-0-100` con otra semántica.
