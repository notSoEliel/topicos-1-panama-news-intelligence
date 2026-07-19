# Manual de Usuario

Fecha de referencia: 18 de julio de 2026.

## Inicio

Ejecutar:

```bash
uv run streamlit run main.py
```

La app abre en pantalla de preparacion. No ejecuta el pipeline automaticamente.

## Configuracion

En la barra lateral:

- **Modo demo/offline transparente:** usa dataset local.
- **Fuentes aprobadas:** selecciona medios para live scraping.
- **URLs por fuente:** limita volumen de articulos.
- **Groq principal:** activa analisis LLM principal.
- **Ollama fallback:** activa fallback local si Groq falla.
- **Ventana live:** define las horas de cobertura que se revisan.
- **Ejecutar monitoreo:** inicia pipeline.
- **Limpiar resultado:** limpia estado actual.

## Ejecucion

Durante la ejecucion se muestra:

- fase actual
- progreso aproximado
- noticia que se esta analizando
- cierre cuando el monitoreo esta listo

## Resultados

La app muestra ocho pestañas: Resumen, Clusters, Alertas, Noticias, Asistente
de datos, Estado fuentes, Historial y Trace Log. La publicación aparece solo
cuando `validation.publishable` es verdadero y se ejecuta desde la barra
lateral con **Publicar snapshot Power BI**.

Para una corrida live, revisar antes de publicar:

1. cobertura por fuente y ventana temporal;
2. método real de análisis por noticia;
3. URLs únicas, fechas y contrato de riesgo;
4. gates de publicación y trace;
5. destino Snowflake y `pipeline_run_id`.
