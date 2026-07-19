"""NLP semantico con TF-IDF, similitud coseno y clustering."""

from __future__ import annotations

import numpy as np
import pandas as pd
from math import ceil
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import silhouette_score
from sklearn.metrics.pairwise import cosine_similarity

from src.analysis.risk import alert_priority, compose_risk, risk_level


MIN_REPORTABLE_SILHOUETTE = 0.15
MIN_CLUSTER_SIZE = 3


SPANISH_STOPWORDS = [
    "para", "como", "pero", "esta", "este", "estos", "estas", "desde", "sobre", "entre",
    "panama", "panameno", "panamena", "noticia", "tras", "sera", "tambien", "donde",
    "cuando", "porque", "segun", "ante", "hasta", "durante", "contra", "todos", "todas",
    "por", "del", "con", "una", "uno", "los", "las", "que", "sus", "mas", "fue", "son",
    "han", "sin", "dos", "tres", "redaccion", "autoridades", "informa", "reporta",
]


def analyze_semantics(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    if df.empty:
        empty = df.assign(
            cluster_id=pd.Series(dtype=int),
            cluster_label=pd.Series(dtype=str),
            cluster_keywords=pd.Series(dtype=str),
            similar_articles=pd.Series(dtype=str),
            semantic_score=pd.Series(dtype=float),
            is_possible_duplicate=pd.Series(dtype=bool),
        )
        return empty, {
            "algorithm": "KMeans",
            "selected_k": 0,
            "silhouette_score": None,
            "inertia": None,
            "n_samples": 0,
            "n_features": 0,
            "candidate_k": [],
            "cluster_sizes": {},
            "cluster_keywords": {},
            "quality_label": "no evaluable",
            "meets_quality_gate": False,
            "is_experimental": True,
            "quality_threshold": MIN_REPORTABLE_SILHOUETTE,
            "candidate_diagnostics": [],
        }
    result = df.copy()
    empty_text = pd.Series("", index=result.index, dtype="string")
    texts = (
        result.get("title", empty_text).fillna("")
        + " "
        + result.get("description", empty_text).fillna("")
        + " "
        + result.get("text", empty_text).fillna("").str.slice(0, 1200)
    )
    if len(result) == 1:
        result["cluster_id"] = 0
        result["cluster_label"] = "Tema unico"
        result["cluster_keywords"] = result.get("topics_text", empty_text)
        result["similar_articles"] = ""
        result["semantic_score"] = 0.0
        result["is_possible_duplicate"] = False
        result["max_duplicate_similarity"] = 0.0
        result["novelty_score"] = 50.0
        result["risk_score"] = result.apply(
            lambda row: compose_risk(row.get("severity_score", 0), row.get("urgency_score", 0), row.get("panama_relevance_score", 0), row.get("affected_scope_score", 0), row.get("novelty_score", 50)),
            axis=1,
        )
        result["criticality"] = result["risk_score"].map(risk_level)
        result["alert_priority"] = result.apply(
            lambda row: alert_priority(row["risk_score"], row.get("panama_relevance_score", 0), row.get("severity_score", 0), row.get("urgency_score", 0)),
            axis=1,
        )
        result["has_priority_alert"] = result["alert_priority"].isin({"P1", "P2"})
        result["requires_human_review"] = result["has_priority_alert"]
        return result, {
            "algorithm": "KMeans",
            "selected_k": 1,
            "silhouette_score": None,
            "inertia": 0.0,
            "n_samples": 1,
            "n_features": 0,
            "candidate_k": [],
            "cluster_sizes": {"0": 1},
            "cluster_keywords": {"0": str(result.iloc[0].get("topics_text", ""))},
            "quality_label": "no evaluable",
            "meets_quality_gate": False,
            "is_experimental": True,
            "quality_threshold": MIN_REPORTABLE_SILHOUETTE,
            "candidate_diagnostics": [],
        }

    vectorizer = TfidfVectorizer(
        max_features=700,
        ngram_range=(1, 2),
        stop_words=SPANISH_STOPWORDS,
        min_df=1,
        token_pattern=r"(?u)\b[a-zA-ZáéíóúñÁÉÍÓÚÑ]{4,}\b",
    )
    matrix = vectorizer.fit_transform(texts)
    max_k = min(8, max(2, len(result) // MIN_CLUSTER_SIZE))
    candidate_k = list(range(2, min(max_k, len(result) - 1) + 1))
    scored_models = []
    candidate_diagnostics = []
    for candidate in candidate_k:
        model = KMeans(n_clusters=candidate, random_state=7, n_init=20)
        candidate_labels = model.fit_predict(matrix)
        sizes = pd.Series(candidate_labels).value_counts()
        min_size = int(sizes.min()) if not sizes.empty else 0
        size_gate = min_size >= max(MIN_CLUSTER_SIZE, ceil(len(result) * 0.05))
        if len(set(candidate_labels)) < 2:
            candidate_diagnostics.append({"k": candidate, "silhouette_score": None, "inertia": float(model.inertia_), "min_cluster_size": min_size, "passes_size_gate": False})
            continue
        score = float(silhouette_score(matrix, candidate_labels, metric="cosine"))
        candidate_diagnostics.append({"k": candidate, "silhouette_score": round(score, 4), "inertia": round(float(model.inertia_), 4), "min_cluster_size": min_size, "passes_size_gate": size_gate})
        if size_gate:
            scored_models.append((score, candidate, model, candidate_labels))

    if scored_models:
        _, n_clusters, model, labels = max(scored_models, key=lambda item: (item[0], -item[1]))
        selected_silhouette = float(silhouette_score(matrix, labels, metric="cosine"))
        inertia = float(model.inertia_)
    else:
        n_clusters = 1
        model = None
        labels = np.zeros(len(result), dtype=int)
        selected_silhouette = None
        inertia = 0.0
    similarity = cosine_similarity(matrix)
    terms = np.array(vectorizer.get_feature_names_out())

    keywords_by_cluster: dict[int, str] = {}
    for cluster_id in sorted(set(labels)):
        cluster_matrix = matrix[np.where(labels == cluster_id)]
        weights = np.asarray(cluster_matrix.mean(axis=0)).ravel()
        ordered = terms[weights.argsort()[::-1]]
        selected: list[str] = []
        for term in ordered:
            if any(term in current or current in term for current in selected):
                continue
            selected.append(term)
            if len(selected) == 3:
                break
        top = selected or ["tema general"]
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
    result["cluster_label"] = [f"Tema {int(label) + 1} · {keywords_by_cluster[int(label)]}" for label in labels]
    result["similar_articles"] = similar_titles
    result["semantic_score"] = semantic_scores
    result["is_possible_duplicate"] = result["semantic_score"] >= 0.72
    result["max_duplicate_similarity"] = result["semantic_score"]
    result["novelty_score"] = ((1 - result["semantic_score"]) * 100).round(1)
    result["risk_score"] = [
        compose_risk(row.get("severity_score", 0), row.get("urgency_score", 0), row.get("panama_relevance_score", 0), row.get("affected_scope_score", 0), row.get("novelty_score", 50))
        for _, row in result.iterrows()
    ]
    result["criticality"] = result["risk_score"].map(risk_level)
    result["alert_priority"] = [
        alert_priority(row.risk_score, row.get("panama_relevance_score", 0), row.get("severity_score", 0), row.get("urgency_score", 0))
        for _, row in result.iterrows()
    ]
    result["has_priority_alert"] = result["alert_priority"].isin({"P1", "P2"})
    result["requires_human_review"] = result["has_priority_alert"]
    metrics = {
        "algorithm": "KMeans",
        "selected_k": int(n_clusters),
        "silhouette_score": round(selected_silhouette, 4) if selected_silhouette is not None else None,
        "inertia": round(inertia, 4),
        "n_samples": int(len(result)),
        "n_features": int(matrix.shape[1]),
        "candidate_k": candidate_k,
        "cluster_sizes": {str(int(cluster_id)): int(sum(labels == cluster_id)) for cluster_id in sorted(set(labels))},
        "cluster_keywords": keywords_by_cluster,
        "quality_label": _cluster_quality(selected_silhouette),
        "meets_quality_gate": bool(selected_silhouette is not None and selected_silhouette >= MIN_REPORTABLE_SILHOUETTE),
        "is_experimental": bool(selected_silhouette is None or selected_silhouette < MIN_REPORTABLE_SILHOUETTE),
        "quality_threshold": MIN_REPORTABLE_SILHOUETTE,
        "candidate_diagnostics": candidate_diagnostics,
    }
    return result, metrics


def _cluster_quality(score: float | None) -> str:
    if score is None:
        return "no evaluable"
    if score >= 0.5:
        return "fuerte"
    if score >= 0.25:
        return "moderada"
    return "débil; exploratorio y requiere revisión humana"


def add_semantic_features(df: pd.DataFrame) -> pd.DataFrame:
    """Backward-compatible wrapper that returns only the enriched DataFrame."""

    result, _ = analyze_semantics(df)
    return result
