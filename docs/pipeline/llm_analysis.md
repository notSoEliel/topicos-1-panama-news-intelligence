# Analisis LLM y Confiabilidad

Fecha de referencia: 18 de julio de 2026.

## Ubicacion

Archivo principal: `src/analysis/llm.py`.

## Orden de proveedores

1. **Groq:** proveedor principal si existe `GROQ_API_KEY`.
2. **Ollama:** fallback local opcional.
3. **Heuristica:** fallback final explicable.

## Prompt y schema

`_prompt` genera un JSON con:

- categorias permitidas
- sentimiento permitido
- rango de `sentiment_score`
- criticidad permitida
- `risk_score` de 0 a 100
- componentes `severity_score`, `urgency_score`, `panama_relevance_score` y `affected_scope_score`
- temas
- resumen
- razon de alerta
- razon de analisis

Groq usa `response_format={"type": "json_object"}` y temperatura 0 para reducir variabilidad.

## Validacion

`_merge_analysis` no acepta la salida del modelo de forma ciega:

- categoria debe estar en `CATEGORIES`
- sentimiento debe ser `positivo`, `neutral` o `negativo`
- criticidad debe ser `bajo`, `moderado`, `alto` o `critico`
- riesgo se limita entre 0 y 100
- temas se normalizan con `_topics`
- texto se normaliza con `_text`
- numeros se convierten con `_float`

## Riesgo y trazabilidad

El LLM propone señales semánticas, pero el `risk_score` y `alert_priority` se recalculan con la fórmula local auditable. P1/P2 son alertas prioritarias y requieren revisión humana. Los insights conservan `evidence_article_keys` y `LLMInsights.csv` registra cuántas noticias sustentan la lectura.

Los análisis exitosos de Groq/Ollama se guardan en cache local ignorado por Git, versionado por contenido, proveedor, modelo y prompt. Repetir una corrida no implica repetir llamadas al proveedor.

## Fallback heuristico

Antes de usar el LLM se calcula un fallback con `heuristic_analyze`. Si el modelo falla, responde mal o no esta disponible, el sistema conserva una salida explicable.

## Valor para defensa

El LLM aporta flexibilidad semantica; la heuristica aporta resiliencia y explicabilidad. La combinacion permite demostrar inteligencia aplicada sin depender totalmente de un servicio externo.

## Consulta de datos

`src/analysis/data_assistant.py` agrega una segunda capacidad LLM: Groq convierte una pregunta del usuario en un plan JSON limitado a intenciones, metricas, dimensiones y filtros permitidos. Pandas ejecuta el calculo y Groq redacta la respuesta usando solo ese resultado y un conjunto pequeno de noticias de evidencia. Sin `GROQ_API_KEY`, la interfaz lo muestra como `heuristica_local`.
