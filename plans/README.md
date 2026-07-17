# Planes de remediación de la auditoría

Generados con la habilidad `improve` el 16 de julio de 2026 sobre el commit
`9538541`. Estos planes son deliberadamente ejecutables por etapas: primero se
corrigen los contratos y el paquete de datos, después Snowflake y el modelo
estrella, luego se reconstruye el informe web y al final se cierra la auditoría
con evidencia punto por punto.

La línea base fue verificada sin modificar el código: `20 passed`, el validador
actual dice que el paquete es válido, pero no detecta los defectos del informe.
El corte actual tiene 50 noticias, una corrida, componentes de riesgo mezclados
entre valores como `0.1`/`0.6` y valores de hasta `95`, ambos timestamps con
offset `+0000`, solo 3 filas en `DimDate`, ocho alias redundantes, K-Means con
`k=8` y silhouette `0.0559`, y la evidencia LLM concatenada en una cadena.

## Orden de ejecución y estado

| Plan | Título | Prioridad | Esfuerzo | Depende de | Estado |
|---|---|---:|---:|---|---|
| [001](001-risk-score-contract.md) | Imponer un contrato único de puntuaciones 0–100 | P1 | M | — | DONE |
| [002](002-panama-time-and-date-dimension.md) | Corregir tiempo de Panamá y completar `DimDate` | P1 | M | 001 | DONE |
| [003](003-canonical-fact-and-alert-semantics.md) | Canonizar `FactNews` y la semántica de alertas | P1 | M | 001, 002 | DONE |
| [004](004-llm-insight-evidence-bridge.md) | Normalizar la evidencia LLM con una tabla puente | P1 | M | 003 | DONE |
| [005](005-clustering-quality-gate.md) | Mejorar y acotar honestamente el clustering | P1 | M | 001 | DONE |
| [006](006-typed-snowflake-star-schema.md) | Tipar Snowflake y verificar el modelo estrella | P1 | L | 002–005 | DONE |
| [007](007-rebuild-six-page-power-bi-report.md) | Reconstruir las seis páginas de Power BI | P1 | L | 006 | IN PROGRESS |
| [008](008-reprocess-publish-and-close-audit.md) | Reprocesar, publicar y cerrar toda la auditoría | P1 | L | 001–007 | IN PROGRESS |

Estados permitidos: `TODO`, `IN PROGRESS`, `DONE`, `BLOCKED: <razón>` y
`REJECTED: <razón>`.

## Matriz de cierre: auditoría

Ningún punto se considera resuelto por documentación o apariencia solamente.
La columna “Se considera hecho cuando” define la prueba de cierre que deberá
aparecer también en `docs/audit/audit_closure_2026-07.md` al terminar el plan
008.

| ID | Hallazgo/decisión auditada | Planes | Se considera hecho cuando | Por qué eso demuestra el cierre |
|---|---|---|---|---|
| A01 | Escalas mezcladas en severidad, urgencia, relevancia y alcance | 001, 008 | Proveedor y fallback declaran contrato `risk-v2-0-100`; payloads ambiguos se rechazan; ninguna fila publicada carece de versión/escala; pruebas cubren 0–1, fuera de rango, NaN e infinito | Ya no se adivina una escala ni se publica un valor ambiguo; el riesgo se recalcula solo con componentes validados |
| A02 | `published_at_panama` aparece como UTC | 002, 006, 008 | Casos cercanos a medianoche conservan `-05:00`, producen el `date_key` local correcto y Snowflake expone `TIMESTAMP_TZ` | Prueba simultáneamente valor, zona y efecto sobre la fecha analítica |
| A03 | Tipos de Power BI/Snowflake ambiguos | 002, 003, 006 | Registro explícito de esquema; fechas son `DATE`/`TIMESTAMP_TZ`, claves `NUMBER`, señales `FLOAT/NUMBER` y flags `BOOLEAN`; consulta a `INFORMATION_SCHEMA` coincide | El tipo deja de depender de inferencia de CSV o de configuración manual accidental |
| A04 | `DimDate` incompleta y en inglés | 002, 008 | Calendario continuo de año completo, sin huecos, con nombres españoles y columnas de orden/fin de semana; para 2026 son 365 filas | Permite ejes y filtros temporales correctos aunque existan días sin noticias |
| A05 | Columnas redundantes en `FactNews` | 003, 008 | Validador prohíbe todos los alias auditados y DAX usa solo campos canónicos | Evita medidas contradictorias y mantiene una única fuente de verdad por concepto |
| A06 | Confusión entre criticidad, prioridad, alerta y revisión humana | 003, 007 | Contrato, DAX, títulos y visuales usan definiciones consistentes; invariantes P1/P2 se comprueban por prueba | El nombre visible y la lógica calculada representan exactamente el mismo concepto |
| A07 | Clustering débil y etiquetas poco defendibles | 005, 007, 008 | Selección de K respeta tamaño mínimo; métricas incluyen gate y diagnóstico; silhouette bajo se muestra como exploratorio; clusters no invaden el resumen ejecutivo | No se oculta la debilidad y se evita presentar separación pobre como conclusión ejecutiva |
| A08 | Evidencia LLM concatenada y no interactiva | 004, 006, 007 | `InsightEvidence` tiene una fila por insight/artículo/run, claves válidas y una selección de insight filtra sus artículos de respaldo | La trazabilidad es relacional, navegable y comprobable, no texto decorativo |
| A09 | Modelo estrella y relaciones | 003, 004, 006, 007 | Captura del modelo muestra dimensiones 1:* hacia hechos, filtros simples y sin rutas ambiguas; las pruebas validan unicidad y cobertura de claves | Demuestra estructura estrella real tanto en el paquete como en Power BI |
| A10 | Dashboard vacío/saturado o con jerarquía incorrecta | 007, 008 | Seis páginas, cada una con objetivo, al menos cuatro visuales no vacíos y dos interacciones; capturas 16:9 revisadas; el resumen no contiene métricas técnicas de ML | La evidencia visual y funcional verifica claridad, densidad útil e interactividad |
| A11 | Conservar lo que ya funcionaba: cobertura 72 h, runs, fuente/run, componentes, LLM y trazabilidad | 008 | Pruebas de regresión y cierre muestran que esos artefactos siguen presentes y poblados | Evita “arreglar” la auditoría eliminando requisitos o capacidades válidas |

## Matriz de cumplimiento del examen semestral

La decisión actualizada del informe auditor se interpreta como distribución de
contenido, nunca como eliminación. Los requisitos se cierran así:

| Requisito del examen | Evidencia obligatoria | Página/artefacto |
|---|---|---|
| Una técnica de ML y su justificación | Texto exacto sobre clustering sin etiquetas, motivo de K-Means, TF-IDF, elección de K, resultados y limitaciones | Páginas 3 y 4; `docs/pipeline/semantic_ml.md` |
| Modelo estrella en Power BI | Relaciones 1:* verificadas, direcciones de filtro y granularidades documentadas | Vista de modelo y captura; plan 006 |
| Dashboards claros e interactivos | Seis páginas completas, cuatro visuales y dos interacciones por página | Plan 007 y capturas |
| Más KPIs | Catálogo DAX sin alias, KPIs ejecutivos, operativos, ML, LLM y calidad | `docs/powerbi/medidas.dax` y páginas 1–6 |
| Uso de LLM | Análisis por noticia, resumen/insights, consultas en lenguaje natural y evidencia de artículos | Streamlit, página 5 y `InsightEvidence` |

La explicación que debe conservarse en documentación, página 4 y defensa es:

> Se eligió clustering porque el problema busca descubrir agrupaciones
> temáticas en noticias sin disponer inicialmente de etiquetas supervisadas.

También debe decir, sin maquillarlo, que K-Means agrupa vectores TF-IDF, que K
se compara con silhouette y tamaño mínimo de grupo, y que un silhouette bajo
implica poca separación: el resultado es exploratorio, no una predicción ni una
conclusión causal.

## Dependencias y reglas comunes

- Trabajar desde `snowflake-integracion` en una rama hija llamada
  `powerbi-audit-remediation`; no usar prefijos atributivos.
- Mensajes de commit imperativos como los observados: `Harden ...`, `Add ...`,
  `Refresh ...`. No hacer push ni abrir PR sin instrucción del operador.
- No modificar `TE1-Parcial2` ni incluir secretos de `.env` en código, planes,
  logs o capturas.
- No borrar el informe/modelo anterior hasta que el v2 haya pasado el plan 008;
  primero se conserva como rollback.
- Si un plan cambia una interfaz que usa un plan posterior, ejecutar de nuevo
  todas las pruebas de los planes anteriores.

## Hallazgos considerados y rechazados

Ninguno. Los once puntos auditados están aceptados, incluidos los requisitos
positivos que deben conservarse.
