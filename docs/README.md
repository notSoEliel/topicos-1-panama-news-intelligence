# Documentación del repositorio

Este índice es la entrada canónica para leer y mantener la documentación de
Panama News Intelligence. La estructura separa implementación, operación,
evidencia y defensa para que un documento histórico no se confunda con el
estado actual del código.

## Ruta recomendada para una persona nueva

1. [Entorno y variables](reference/environment.md): requisitos, instalación,
   variables y modos de ejecución.
2. [Manual de usuario](user_guide/user_manual.md): cómo iniciar una corrida y
   qué revisar en Streamlit.
3. [Arquitectura](architecture/README.md): decisiones y límites del diseño.
4. [Pipeline paso a paso](pipeline/pipeline_step_by_step.md): recorrido desde
   auditoría hasta publicación.
5. [Contratos de datos](reference/data_contracts.md): campos, granularidad,
   identidad y señales analíticas.
6. [Etapa Snowflake](snowflake_stage1.md): autenticación, publicación y
   operación del repositorio analítico.
7. [Paquete Power BI](powerbi/README.md): tablas, relaciones, medidas y
   refresco desde Snowflake.

## Índice por propósito

### Arquitectura y decisiones

- [Arquitectura general](architecture/README.md)
- [Análisis](architecture/ANALYSIS.md)
- [Scraping](architecture/SCRAPING.md)
- [Limitaciones del scraping](architecture/SCRAPING_LIMITATIONS.md)
- [Documento maestro](enterprise/DOCUMENTACION_COMPLETA_SEMESTRAL.md)

### Operación del pipeline

- [Pipeline paso a paso](pipeline/pipeline_step_by_step.md)
- [Flujo de scraping](pipeline/scraping_flow.md)
- [Análisis LLM](pipeline/llm_analysis.md)
- [ML/NLP semántico](pipeline/semantic_ml.md)
- [Entorno y variables](reference/environment.md)
- [Dependencias y uso real](reference/dependencies.md)
- [Inventario de archivos](reference/file_inventory.md)
- [Contratos de datos](reference/data_contracts.md)

### Fuentes y auditoría

- [Resumen de auditoría](sources/auditoria_fuentes.md)
- [Fichas por fuente](sources/)
- [Cierre de auditoría](audit/audit_closure_2026-07.md)

### Streamlit y uso humano

- [Manual de usuario](user_guide/user_manual.md)
- [Secciones del dashboard](user_guide/dashboard_sections.md)
- [Modos demo/offline](user_guide/demo_modes.md)
- [Guía de interpretación](user_guide/interpretation_guide.md)

### Snowflake y Power BI

- [Etapa Snowflake](snowflake_stage1.md)
- [Paquete Power BI](powerbi/README.md)
- [Modelo estrella](powerbi/modelo_estrella.md)
- [Catálogo KPI](powerbi/kpi_catalog.md)
- [Medidas DAX](powerbi/medidas.dax)
- [Layout de páginas](powerbi/reporte_layout.md)
- [Reporte web](powerbi/reporte_web.md)
- [Entrega y refresco](powerbi/entrega_y_refresco.md)
- [Handoff de Power BI](powerbi/HANDOFF_COMPUTER_USE.md)

### Defensa y presentación

- [Guía de defensa](defense/defense_guide.md)
- [Guion de demo](defense/demo_script.md)
- [Preguntas técnicas](defense/technical_questions.md)
- [Valor del proyecto](defense/project_value.md)
- [Limitaciones y riesgos](defense/limitations_and_risks.md)

## Qué documento es autoritativo

Cuando dos documentos discrepan, usar este orden:

1. Código ejecutable y contratos de `src/`.
2. Manifiestos y tablas del último snapshot en `data/`.
3. [Cierre de auditoría](audit/audit_closure_2026-07.md), que registra qué se
   verificó y qué quedó pendiente.
4. Documentos de referencia y guías de operación.
5. Documentos históricos o handoffs de una etapa anterior.

El documento maestro resume el sistema, pero no sustituye contratos ni el
cierre de auditoría. Las fichas de fuentes se regeneran con
`uv run python -m src.audit.run_source_audit`; el CSV de puntajes y las fichas
deben reflejar la misma selección final.

## Convenciones editoriales

- Las fechas de referencia se escriben como `AAAA-MM-DD`.
- Las cifras de una corrida se etiquetan como **snapshot** y no como estado
  permanente.
- **Implementado** describe comportamiento comprobado en código o pruebas.
- **Pendiente** describe una tarea abierta, no una capacidad existente.
- Los nombres de tablas, columnas, variables y comandos usan código inline.
- No se guardan contraseñas, tokens, claves privadas ni valores de `.env`.

## Verificación documental

Desde la raíz del repositorio:

```bash
uv run python -m pytest -q
uv run python scripts/validate_deliverable.py
```

Los enlaces relativos de Markdown deben apuntar a archivos existentes. Si se
regenera una auditoría de fuentes, revisar también que `final_selection` sea
igual en las fichas individuales, `docs/sources/auditoria_fuentes.md` y
`data/audit/source_scores.csv`.
