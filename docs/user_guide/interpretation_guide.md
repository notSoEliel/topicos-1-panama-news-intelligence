# Guia de Interpretacion

Fecha de referencia: 18 de julio de 2026.

## Sentimiento

Indica tono general de la noticia: positivo, neutral o negativo. Puede venir de Groq, Ollama o heuristica.

## Criticidad

Clasifica urgencia: baja, media o alta. Una noticia de seguridad, corrupcion, crisis o protesta puede elevar criticidad.

## Indice de riesgo

`risk_score` va de 0 a 100. No es prediccion oficial; es una senal ejecutiva para priorizar lectura.

## Temas emergentes

Se calculan desde keywords de clusters. Ayudan a detectar terminos frecuentes en la cobertura.

## Clusters

Agrupan noticias con vocabulario y contexto parecido. Un cluster puede representar una agenda comun entre medios.

## Noticias similares

`similar_articles` lista titulos semanticamente cercanos. Puede indicar duplicidad, continuidad de cobertura o tema compartido.
