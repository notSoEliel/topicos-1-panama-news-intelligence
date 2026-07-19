# Plan 005: Mejorar la selección/etiquetado de clusters y aplicar un gate honesto

> **Instrucciones del ejecutor**: este plan no promete “subir” artificialmente
> el silhouette. Mejora el procedimiento y obliga a mostrar la calidad real. No
> elimines ML del proyecto ni de Power BI: es requisito del examen. Actualiza 005.
>
> **Drift check (primero)**: `git diff --stat 9538541..HEAD -- src/analysis/semantic.py src/powerbi/export.py docs/pipeline/semantic_ml.md docs/powerbi tests`

## Estado

- **Prioridad**: P1
- **Esfuerzo**: M
- **Riesgo**: MED
- **Depende de**: 001
- **Categoría**: ml-quality, tests, docs
- **Planificado en**: commit `9538541`, 2026-07-16

## Por qué importa

El corte actual elige `k=8` con silhouette `0.0559` y etiquetas de una sola
palabra poco representativas. El examen exige aplicar y justificar ML, no
ocultar resultados débiles. La remediación debe evitar clusters diminutos,
mejorar etiquetas, conservar métricas y declarar el resultado exploratorio
cuando la separación siga baja.

## Estado actual

- `src/analysis/semantic.py:88-108`: prueba k=2..8 y elige el mayor silhouette,
  sin gate de tamaño mínimo.
- Líneas 119–136: usa las cinco palabras de mayor peso y etiqueta solo con la
  primera.
- Líneas 168–175 ya llaman “débil” a score <0.25, pero no existe un campo
  machine-checkable que impida presentarlo como fuerte.
- Actual: 50 muestras, 700 features, k=8, silhouette 0.0559.

## Comandos necesarios

| Propósito | Comando | Esperado |
|---|---|---|
| ML focal | `uv run python -m pytest -q tests/test_semantic_quality.py` | todas pasan |
| Regresión | `uv run python -m pytest -q` | todas pasan |
| Validador | `uv run python scripts/validate_deliverable.py` | reconoce gate y diagnóstico |

## Alcance

**Dentro**:

- `src/analysis/semantic.py`
- `src/powerbi/export.py`
- `scripts/validate_deliverable.py`
- `tests/test_semantic_quality.py` (crear)
- `tests/test_semester_requirements.py`
- `docs/pipeline/semantic_ml.md`
- `docs/reference/data_contracts.md`
- `docs/powerbi/reporte_layout.md`
- `docs/defense/technical_questions.md`
- `docs/defense/limitations_and_risks.md`

**Fuera**:

- Sustituir K-Means por modelo supervisado o embeddings externos.
- Eliminar clustering, silhouette o resultados del Excel/Power BI.
- Declarar “modelo predictivo”; este uso es no supervisado y exploratorio.

## Flujo Git

- Rama: `powerbi-audit-remediation`.
- Commit: `Harden clustering quality and interpretation`.
- No push.

## Pasos

### 1. Reforzar preprocesamiento y candidatos

Conservar TF-IDF + K-Means para no cambiar la técnica del examen, pero:

- ampliar stopwords de boilerplate/fuentes y normalizar espacios/case;
- usar `sublinear_tf=True`, `max_df=0.90`, n-gramas (1,2) y un límite de
  features documentado;
- limitar k a valores que puedan dejar al menos 3 noticias por cluster;
- rechazar candidatos cuyo cluster mínimo tenga menos de
  `max(3, ceil(n_samples * 0.05))` elementos;
- guardar diagnóstico de cada candidato: k, silhouette, inercia, tamaño mínimo
  y si pasó el gate de tamaño.

Si ningún candidato pasa tamaño, devolver un tema único/no evaluable y explicar
la causa; no forzar k.

**Verificar**: fixture con un singleton tentador no permite el candidato que lo
produce; el diagnóstico lo marca rechazado.

### 2. Crear etiquetas temáticas defendibles

Extraer hasta tres términos/bi-gramas representativos del centroide del cluster,
eliminando redundancia (no mostrar a la vez `seguridad` y `seguridad pública` si
el segundo explica al primero) y tokens de fuente/autor. Etiqueta objetivo:
`Tema N · termino 1 / termino 2`, nunca una afirmación semántica generada por
LLM. Conservar `cluster_keywords` completo para auditoría.

**Verificar**: corpus sintético de seguridad, economía y salud produce etiquetas
estables con vocabulario de cada grupo y sin nombres de fuentes.

### 3. Aplicar el gate de calidad de presentación

Definir `MIN_REPORTABLE_SILHOUETTE = 0.15` y añadir a métricas:

- `meets_quality_gate: bool`
- `quality_threshold: 0.15`
- `is_experimental: bool`
- `interpretation` en español
- `candidate_diagnostics`

Un score bajo no elimina clusters ni métricas: marca el análisis como
exploratorio. `MLModelMetrics` y `DimCluster` deben exportar el flag/advertencia.
El resumen ejecutivo no usará clusters; páginas 3 y 4 sí los mostrarán con la
advertencia visible.

**Verificar**: score 0.0559 → `meets_quality_gate=False`, `is_experimental=True`
y texto que menciona poca separación/revisión humana.

### 4. Alinear la defensa semestral

Incluir en documentación y tooltip:

> Se eligió clustering porque el problema busca descubrir agrupaciones
> temáticas en noticias sin disponer inicialmente de etiquetas supervisadas.

Explicar TF-IDF, distancia/coseno para evaluación, K-Means, elección de K,
silhouette, tamaño mínimo y limitación. No ocultar el valor bajo ni presentarlo
como fallo del pipeline: es evidencia de que el corpus tiene fronteras temáticas
solapadas.

**Verificar**: tests documentales encuentran la justificación, K-Means,
silhouette, “exploratorio” y “no supervisado”.

## Plan de pruebas

Corpus claramente separable, corpus solapado, dos noticias, singleton,
reproducibilidad con `random_state=7`, etiquetas y exportación de diagnóstico.

## Criterios de terminado

- [ ] Ningún k seleccionado viola tamaño mínimo.
- [ ] Métricas registran todos los candidatos y gate.
- [ ] Etiquetas usan más contexto y excluyen boilerplate.
- [ ] Score bajo se conserva y se declara exploratorio.
- [ ] Técnica y justificación siguen visibles para el examen.
- [ ] Tests/validador/suite pasan y fila 005 actualizada.

## Condiciones STOP

- Para mejorar score habría que cambiar de técnica o corpus sin aprobación.
- El corpus tiene menos muestras que el mínimo para evaluar silhouette.
- Un cambio hace resultados no deterministas.

## Notas de mantenimiento

El umbral 0.15 es un gate de presentación para este proyecto, no una regla
universal. Cambiarlo exige justificarlo y actualizar pruebas/documentación.
