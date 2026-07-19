# ML/NLP Semantico

Fecha de referencia: 18 de julio de 2026.

## Ubicacion

Archivo: `src/analysis/semantic.py`.

Funciones principales: `analyze_semantics` y `add_semantic_features` como wrapper compatible.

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

KMeans agrupa noticias por cercania semantica. Se evalua `k` entre 2 y 8, limitado por el tamaño del corte, y se selecciona el valor con mayor silhouette score. Esto evita justificar el numero de grupos solo por una regla arbitraria y deja evidencia de la decision en `data/analysis/ml_metrics.json` y `data/powerbi/MLModelMetrics.csv`.

El modelo usa `random_state=7` y `n_init=20` para que el resultado sea reproducible. En datasets con una sola noticia se conserva un tema unico y se informa que no existe silhouette score.

## Keywords

Para cada cluster se promedian pesos TF-IDF y se toman los terminos mas representativos. Eso alimenta `cluster_keywords` y `cluster_label`.

## Importancia

La capa ML permite:

- detectar temas emergentes
- agrupar cobertura similar
- encontrar posibles duplicados entre medios
- complementar categorias LLM con evidencia matematica del texto

## Resultados

El pipeline exporta `cluster_assignments.csv` con la asignacion de cada noticia y las metricas del modelo. `quality_label` clasifica el resultado como fuerte, moderada, débil o no evaluable. El silhouette score se interpreta como separacion relativa de los grupos; un valor bajo indica que las noticias comparten vocabulario entre clusters y debe explicarse como una agrupacion exploratoria, no como una clasificacion definitiva.
## Justificación y gate de calidad

Se eligió clustering porque el problema busca descubrir agrupaciones temáticas
en noticias sin disponer inicialmente de etiquetas supervisadas. TF-IDF
representa títulos y texto, K-Means propone agrupaciones reproducibles y el
silhouette compara cohesión y separación entre grupos. Se prueban distintos
valores de `k`, se descartan candidatos con clusters demasiado pequeños y se
conserva el mejor candidato válido.

El gate de reporte es `silhouette >= 0.15`. Un valor inferior no elimina el
resultado: lo marca como exploratorio, exige revisión humana y no permite usarlo
como una predicción ni como una conclusión causal.
