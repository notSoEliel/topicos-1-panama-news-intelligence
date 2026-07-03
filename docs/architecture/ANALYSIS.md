# Analisis

Referencia ampliada:

- [Analisis LLM y confiabilidad](../pipeline/llm_analysis.md)
- [ML/NLP semantico](../pipeline/semantic_ml.md)
- [Contratos de datos](../reference/data_contracts.md)

El analisis tiene tres niveles:

1. Groq como proveedor principal si `GROQ_API_KEY` esta disponible.
2. Ollama local opcional si Groq falla o no esta configurado.
3. Heuristicas locales explicables como ultimo fallback.

El enriquecimiento agrega categoria, sentimiento, criticidad, indice de riesgo, temas, resumen y razon de analisis. Luego `src/analysis/semantic.py` calcula clusters, keywords, similitud coseno y posibles duplicados entre medios.
