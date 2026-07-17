# Plan 007: Reconstruir las seis páginas de Power BI con densidad, jerarquía e interacción

> **Instrucciones del ejecutor**: usa Computer Use para Power BI Web si está
> disponible. Construye un informe v2 desde el modelo corregido; conserva el
> anterior como rollback hasta que 008 cierre. No declares una página terminada
> sin verla completa y probar sus interacciones. Actualiza 007.
>
> **Drift check (primero)**: `git diff --stat 9538541..HEAD -- docs/powerbi data/powerbi/panama_news_theme.json scripts/validate_powerbi_evidence.py`

## Estado

- **Prioridad**: P1
- **Esfuerzo**: L
- **Riesgo**: HIGH
- **Depende de**: 006
- **Categoría**: ux, dashboard, docs, acceptance
- **Planificado en**: commit `9538541`, 2026-07-16

## Por qué importa

El reporte actual es funcional pero visualmente insuficiente y fue rechazado
por su composición. A la vez, el examen exige ML, modelo estrella, dashboards,
KPIs y LLM; no se puede resolver la saturación eliminando esos elementos. La
solución es una arquitectura de seis páginas con una narrativa clara y evidencia
visual/funcional de cada una.

## Estado actual

- `docs/powerbi/reporte_web.md:58-60` reconoce que la composición inicial era
  insuficiente.
- `docs/powerbi/reporte_layout.md` pide cuatro visuales y dos interacciones, pero
  aún coloca preguntas LLM en resumen y no define una grilla visual verificable.
- Las capturas actuales en `docs/powerbi/evidence/` no son prueba suficiente de
  tipos, relaciones ni todas las interacciones.
- El requisito actualizado obliga a conservar exactamente estas seis páginas:
  Resumen ejecutivo; Riesgo y alertas; Temas y clusters; Calidad del modelo ML;
  Evidencia LLM; Cobertura y trazabilidad.

## Comandos/herramientas necesarias

| Propósito | Acción | Esperado |
|---|---|---|
| Paquete | `uv run python scripts/validate_deliverable.py` | exit 0 antes de abrir Power BI |
| Evidencia | `uv run python scripts/validate_powerbi_evidence.py` | seis páginas + modelo + interacciones válidas |
| UI | Computer Use en Brave/Power BI Web | modelo v2 guardado y refrescado |
| Visual QA | abrir cada PNG con inspección visual | sin vacíos, cortes, solapamientos ni visuales en error |

## Toolkit sugerido

- Invocar `computer-use:computer-use` para operar Brave y Power BI Web.
- Usar `view_image` para inspeccionar cada captura guardada, no solo confiar en
  que el archivo existe.

## Alcance

**Dentro**:

- Informe/modelo semántico v2 en workspace `Semestral Topicos 1`.
- `docs/powerbi/reporte_layout.md`
- `docs/powerbi/reporte_web.md`
- `docs/powerbi/medidas.dax`
- `docs/powerbi/kpi_catalog.md`
- `docs/powerbi/visual_acceptance.md` (crear)
- `data/powerbi/panama_news_theme.json`
- `docs/powerbi/evidence/audit/` (crear capturas y manifest)
- `scripts/validate_powerbi_evidence.py` (crear)
- `tests/test_semester_requirements.py`

**Fuera**:

- Eliminar el informe/modelo anterior antes del cierre 008.
- Cambiar datos o lógica ML desde la UI de Power BI.
- Ocultar clustering, silhouette bajo o LLM para simplificar.
- Modificar `TE1-Parcial2`.

## Flujo Git

- Rama: `powerbi-audit-remediation`.
- Commit: `Rebuild the six-page Power BI report` (documentación/evidencia).
- No push.

## Pasos

### 1. Crear el modelo/informe v2 y aplicar el sistema visual

Crear `Panama News Intelligence Model v2` e informe
`Panama News Intelligence Semestral v2` desde Snowflake en modo Import. Cargar
solo tablas canónicas del manifest; no usar `FactNewsHistory` como fact ejecutiva.
Configurar tipos y relaciones exactamente como 006; tomar una captura de modelo.

Canvas 16:9 de 1440×810. Sistema:

- fondo `#07111F`, superficies `#0F1B2D`, borde `#22324A`;
- texto `#E5EEF9`, secundario `#94A3B8`;
- cyan `#38BDF8` principal, amber `#F59E0B` advertencia, rose `#F43F5E`
  P1/alto riesgo, green `#22C55E` correcto;
- grilla de 12 columnas, margen 24 px, gutter 16 px; header 64 px, filtros
  56 px, tarjetas 104–120 px;
- títulos 24/18 px, valores KPI 28–36 px, etiquetas mínimo 11 px;
- no más de seis colores categóricos simultáneos ni fondos blancos aislados.

Aplicar tema JSON primero. Usar alineación/tamaño exactos y contenedores; no
dejar más de una columna de grilla vacía salvo respiración deliberada.

**Verificar**: modelo sin relaciones ambiguas; primer canvas llena al menos 90%
del área útil y ningún visual usa el azul Power BI por defecto fuera del tema.

### 2. Construir página 1 — Resumen ejecutivo

Objetivo: responder “qué pasó y dónde mirar” sin métricas técnicas.

- Slicers: fuente, categoría, sentimiento y fecha; filtro de página
  `DimRun[is_latest_published]=TRUE()`.
- KPIs: Total noticias, Fuentes activas, Alertas prioritarias P1/P2, Riesgo
  promedio, Noticias últimas 72h y Fuentes desactualizadas.
- Visuales: noticias por fecha; riesgo promedio por fuente; composición temática;
  estado de cobertura por fuente; tabla compacta de alertas destacadas; bloque
  de observaciones/insight ejecutivo.
- No incluir silhouette, k, inercia, clusters ni preguntas sugeridas.

Interacciones: seleccionar fuente filtra fecha/temas/alertas; seleccionar tema
filtra alertas y KPIs. Verificar con una selección que cambie al menos dos
valores y luego limpiar.

### 3. Construir página 2 — Riesgo y alertas

Objetivo: priorización operativa.

- KPIs: P1, P2, P3, requieren revisión humana, riesgo máximo.
- Visuales: distribución de riesgo; riesgo por fuente; severidad vs urgencia con
  color por prioridad; matriz fuente×categoría; tabla amplia con fecha Panamá,
  título, fuente, categoría, prioridad, criticidad, riesgo, razón, método y URL.
- Formato condicional rose/amber; URLs como enlace; filtro último corte.

Interacciones: prioridad filtra tabla/dispersión; selección de fuente filtra
matriz/KPIs. No llamar “crítica” a una fila solo por banda si no es P1/P2.

### 4. Construir página 3 — Temas y clusters

Objetivo: mostrar técnica no supervisada y resultados temáticos.

- KPIs: clusters activos, tamaño de muestra, k seleccionado, estado
  exploratorio/quality gate.
- Visuales: volumen y riesgo por cluster; keywords/etiquetas; temas emergentes;
  tabla de artículos del cluster; distribución categoría/sentimiento.
- Mostrar banner visible si `is_experimental=True`: “Separación débil; interpretar
  como exploración temática, no predicción”.
- Filtro último corte.

Interacciones: cluster filtra artículos/temas; categoría filtra clusters/tabla.
No esconder el resultado por silhouette bajo.

### 5. Construir página 4 — Calidad del modelo ML

Objetivo: justificar y explicar el modelo requerido por el examen.

- Tarjetas: algoritmo, k, silhouette, inercia, features, muestras y gate.
- Tabla/gráfico de diagnósticos candidatos k con silhouette y tamaño mínimo.
- Distribución de tamaños por cluster y panel de limitaciones.
- Bloque textual obligatorio con la justificación de clustering sin etiquetas,
  por qué K-Means, TF-IDF, cómo se elige K y qué significa silhouette bajo.

Interacciones: seleccionar candidato/cluster resalta diagnóstico y tamaño;
tooltip técnico explica cohesión/separación. No usar “predicción” para el output.

### 6. Construir página 5 — Evidencia LLM

Objetivo: demostrar análisis por noticia, resumen y respaldo del LLM.

- KPIs: proveedor, estado, número de insights, artículos de evidencia y métodos
  de análisis.
- Visuales: lista de `LLMInsights`; tarjeta de resumen; fuente/tema principal;
  tabla de artículos respaldados vía `InsightEvidence`; distribución
  Groq/Ollama/heurística; preguntas sugeridas fuera del resumen ejecutivo.
- Usar `Articulo es evidencia seleccionada = 1` como filtro del visual de
  artículos.

Interacciones: seleccionar insight cambia artículos; seleccionar artículo
muestra razón, resumen y URL. Probar con dos insights y capturar el cambio.

### 7. Construir página 6 — Cobertura y trazabilidad

Objetivo: explicar ejecución, fuentes y calidad de datos.

- KPIs: run actual, fecha de generación, fuentes con datos, fuentes stale,
  completitud, duplicados potenciales.
- Visuales: `FactSourceRun` por fuente; frescura; estado de auditoría; métodos de
  extracción/análisis; tabla `DimRun`; detalle de snapshot/lineage.
- Esta página puede comparar runs; los visuales ejecutivos internos que pretendan
  un solo corte deben declararlo.

Interacciones: run filtra cobertura/estado; fuente filtra frescura/métodos.
Incluir nota visible: demo/offline es explícito y no se publica.

### 8. Capturar y validar evidencia

Guardar capturas 1440×810 o mayores:

`01-resumen-ejecutivo.png`, `02-riesgo-alertas.png`,
`03-temas-clusters.png`, `04-calidad-ml.png`, `05-evidencia-llm.png`,
`06-cobertura-trazabilidad.png`, `07-modelo-relaciones.png`,
`08-interaccion-resumen.png`, `09-interaccion-llm.png`.

Crear `docs/powerbi/evidence/audit/manifest.json` con, por página: objetivo,
lista de visuales, filtros, dos interacciones probadas, screenshot y resultado
no vacío. `validate_powerbi_evidence.py` comprueba nombres, dimensiones mínimas,
manifest completo y que los PNG no sean idénticos; no sustituye inspección.

Abrir cada imagen. Repetir captura si hay scroll, paneles de edición, menús,
texto cortado, solapamientos, márgenes incoherentes, visual vacío o error.

## Plan de pruebas

- Refresco desde Snowflake y no desde Excel/OneDrive.
- Cuatro visuales y dos interacciones por página.
- Filtro latest en páginas 1–5; trazabilidad permite historial.
- Tabla LLM cambia al seleccionar insight.
- Navegación entre las seis páginas.
- Capturas limpias e inspeccionadas.

## Criterios de terminado

- [ ] Seis páginas exactas y con objetivo distinto.
- [ ] ML, justificación, modelo estrella, dashboards, KPIs y LLM siguen visibles.
- [ ] Página 1 no está saturada con técnica ML.
- [ ] Cada página ≥4 visuales no vacíos y ≥2 interacciones probadas.
- [ ] Filtros latest e historial aplicados donde corresponde.
- [ ] Modelo y capturas inspeccionados visualmente.
- [ ] Validador de evidencia y suite pasan; fila 007 actualizada.

## Condiciones STOP

- Power BI bloquea edición, conexión, credenciales, refresh o guardado por
  licencia/permisos. Reportar pantalla, acción exacta y mensaje.
- Un visual necesario queda vacío con el paquete validado.
- Configurar la evidencia LLM exige relación bidireccional.
- No se puede verificar visualmente una página completa.

## Notas de mantenimiento

Solo después de 008 se puede promover v2 al nombre canónico. El informe previo
permanece como rollback durante esta etapa.
