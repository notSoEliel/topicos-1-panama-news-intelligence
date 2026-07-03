# Manual de Usuario

Fecha de referencia: 3 de julio de 2026.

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
- **Ejecutar monitoreo:** inicia pipeline.
- **Limpiar resultado:** limpia estado actual.

## Ejecucion

Durante la ejecucion se muestra:

- fase actual
- progreso aproximado
- noticia que se esta analizando
- cierre cuando el monitoreo esta listo

## Resultados

La app muestra metricas, graficos, clusters, alertas, noticias, estado por fuente y trace log.
