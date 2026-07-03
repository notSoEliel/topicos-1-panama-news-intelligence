# ML/NLP Semantico

Fecha de referencia: 3 de julio de 2026.

## Ubicacion

Archivo: `src/analysis/semantic.py`.

Funcion principal: `add_semantic_features`.

## TF-IDF

TF-IDF significa Term Frequency-Inverse Document Frequency. Convierte texto en vectores numericos donde pesan mas los terminos relevantes para una noticia y menos las palabras comunes.

En el proyecto se usa con:

- titulo
- descripcion
- primeros 1200 caracteres del texto
- stopwords en espanol
- unigramas y bigramas
- maximo 700 features

## Similitud coseno

`cosine_similarity` compara vectores TF-IDF. Si dos noticias tienen vocabulario y temas parecidos, su similitud sube.

El campo `semantic_score` representa la mayor similitud de una noticia contra otra. Si es mayor o igual a 0.72, `is_possible_duplicate` marca posible duplicado o cobertura muy parecida.

## KMeans

KMeans agrupa noticias por cercania semantica. El proyecto limita clusters a un maximo de 5 para que la visualizacion sea defendible y no fragmente demasiado un dataset pequeno.

## Keywords

Para cada cluster se promedian pesos TF-IDF y se toman los terminos mas representativos. Eso alimenta `cluster_keywords` y `cluster_label`.

## Importancia

La capa ML permite:

- detectar temas emergentes
- agrupar cobertura similar
- encontrar posibles duplicados entre medios
- complementar categorias LLM con evidencia matematica del texto
