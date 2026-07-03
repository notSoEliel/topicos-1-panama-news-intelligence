"""NLP semantico con TF-IDF, similitud coseno y clustering."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


SPANISH_STOPWORDS = [
    "para", "como", "pero", "esta", "este", "estos", "estas", "desde", "sobre", "entre",
    "panama", "panameno", "panamena", "noticia", "tras", "sera", "tambien", "donde",
    "cuando", "porque", "segun", "ante", "hasta", "durante", "contra", "todos", "todas",
    "por", "del", "con", "una", "uno", "los", "las", "que", "sus", "mas", "fue", "son",
    "han", "sin", "dos", "tres", "redaccion", "autoridades", "informa", "reporta",
]


def add_semantic_features(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df.assign(cluster_id=[], cluster_label=[], cluster_keywords=[], similar_articles=[], semantic_score=[])
    result = df.copy()
    texts = (
        result.get("title", "").fillna("")
        + " "
        + result.get("description", "").fillna("")
        + " "
        + result.get("text", "").fillna("").str.slice(0, 1200)
    )
    if len(result) == 1:
        result["cluster_id"] = 0
        result["cluster_label"] = "Tema unico"
        result["cluster_keywords"] = result.get("topics_text", "")
        result["similar_articles"] = ""
        result["semantic_score"] = 0.0
        return result

    vectorizer = TfidfVectorizer(
        max_features=700,
        ngram_range=(1, 2),
        stop_words=SPANISH_STOPWORDS,
        min_df=1,
        token_pattern=r"(?u)\b[a-zA-ZáéíóúñÁÉÍÓÚÑ]{4,}\b",
    )
    matrix = vectorizer.fit_transform(texts)
    n_clusters = max(1, min(5, len(result) // 3 or 1))
    labels = KMeans(n_clusters=n_clusters, random_state=7, n_init="auto").fit_predict(matrix) if n_clusters > 1 else np.zeros(len(result), dtype=int)
    similarity = cosine_similarity(matrix)
    terms = np.array(vectorizer.get_feature_names_out())

    keywords_by_cluster: dict[int, str] = {}
    for cluster_id in sorted(set(labels)):
        cluster_matrix = matrix[np.where(labels == cluster_id)]
        weights = np.asarray(cluster_matrix.mean(axis=0)).ravel()
        top = terms[weights.argsort()[::-1][:5]]
        keywords_by_cluster[int(cluster_id)] = ", ".join(top)

    similar_titles = []
    semantic_scores = []
    for idx, row in enumerate(similarity):
        order = [i for i in row.argsort()[::-1] if i != idx]
        top = order[:3]
        similar_titles.append(" | ".join(str(result.iloc[i]["title"]) for i in top if row[i] >= 0.18))
        semantic_scores.append(round(float(row[top[0]]) if top else 0.0, 3))

    result["cluster_id"] = labels
    result["cluster_keywords"] = [keywords_by_cluster[int(label)] for label in labels]
    result["cluster_label"] = [f"Cluster {int(label) + 1}: {keywords_by_cluster[int(label)].split(',')[0]}" for label in labels]
    result["similar_articles"] = similar_titles
    result["semantic_score"] = semantic_scores
    result["is_possible_duplicate"] = result["semantic_score"] >= 0.72
    return result
