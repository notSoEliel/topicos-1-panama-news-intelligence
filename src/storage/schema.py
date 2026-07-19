"""Esquema Snowflake explícito para el paquete Power BI."""

from __future__ import annotations


COMMON_TEXT = {
    "article_key": "VARCHAR", "observation_key": "VARCHAR", "pipeline_run_id": "VARCHAR",
    "source_key": "VARCHAR", "category_key": "VARCHAR", "sentiment_key": "VARCHAR",
    "criticality_key": "VARCHAR", "analysis_method_key": "VARCHAR", "alert_priority_key": "VARCHAR",
    "title": "VARCHAR", "url": "VARCHAR", "canonical_url": "VARCHAR", "author": "VARCHAR",
    "section": "VARCHAR", "summary": "VARCHAR", "topics": "VARCHAR", "cluster_label": "VARCHAR",
    "cluster_keywords": "VARCHAR", "alert_priority": "VARCHAR", "extraction_method": "VARCHAR",
    "analysis_method": "VARCHAR", "analysis_reason": "VARCHAR", "alert_reason": "VARCHAR",
    "risk_contract_version": "VARCHAR", "run_mode": "VARCHAR", "generated_at_utc": "TIMESTAMP_TZ",
    "snapshot_mode": "VARCHAR", "generated_at": "TIMESTAMP_TZ", "data_label": "VARCHAR",
    "provider": "VARCHAR", "status": "VARCHAR", "insight_type": "VARCHAR", "insight_title": "VARCHAR",
    "insight_text": "VARCHAR", "insight_id": "VARCHAR", "article_key": "VARCHAR",
}

NUMBERS = {
    "date_key": "NUMBER", "cluster_key": "NUMBER", "article_count": "NUMBER", "word_count": "NUMBER",
    "score_scale": "NUMBER", "selected_k": "NUMBER", "n_samples": "NUMBER", "n_features": "NUMBER",
    "window_hours": "NUMBER", "source_count": "NUMBER", "evidence_count": "NUMBER", "evidence_rank": "NUMBER",
    "metric_value": "FLOAT", "articles_extracted": "NUMBER", "audit_score": "FLOAT", "articles_in_snapshot": "NUMBER",
    "month": "NUMBER", "month_sort": "NUMBER", "week": "NUMBER", "day": "NUMBER", "day_of_week": "NUMBER",
    "year": "NUMBER", "inertia": "FLOAT", "silhouette_score": "FLOAT", "quality_threshold": "FLOAT",
    "articles": "NUMBER", "average_risk": "FLOAT", "freshness_hours": "FLOAT", "critical_alerts": "NUMBER",
    "published_from": "DATE", "published_to": "DATE", "run_count": "NUMBER",
}

FLAGS = {
    "is_latest_published": "BOOLEAN", "has_priority_alert": "BOOLEAN", "requires_human_review": "BOOLEAN",
    "is_possible_duplicate": "BOOLEAN", "is_stale": "BOOLEAN", "robots_allowed": "BOOLEAN",
    "final_selection": "BOOLEAN", "selected_in_snapshot": "BOOLEAN", "is_weekend": "BOOLEAN",
    "meets_quality_gate": "BOOLEAN", "is_experimental": "BOOLEAN", "is_latest": "BOOLEAN",
}

TIMESTAMPS = {
    "published_at_utc": "TIMESTAMP_TZ", "published_at_panama": "TIMESTAMP_TZ",
    "latest_article_at_utc": "TIMESTAMP_TZ", "oldest_article_at_utc": "TIMESTAMP_TZ",
}

FLOATS = {
    "severity_score", "urgency_score", "panama_relevance_score", "affected_scope_score",
    "novelty_score", "max_duplicate_similarity", "risk_score", "sentiment_score", "semantic_score",
    "extraction_completeness", "silhouette_score", "inertia", "average_risk",
}

TABLE_EXTRA = {
    "DimDate": {"date": "DATE", "month_name": "VARCHAR", "year_month": "VARCHAR", "day_name": "VARCHAR", "quarter": "VARCHAR"},
    "DimSource": {"source": "VARCHAR", "base_url": "VARCHAR", "robots_url": "VARCHAR", "sitemap_url": "VARCHAR", "recommendation": "VARCHAR", "final_selection_reason": "VARCHAR", "source_status": "VARCHAR"},
    "DimCategory": {"category": "VARCHAR"},
    "DimSentiment": {"sentiment": "VARCHAR"},
    "DimCriticality": {"criticality": "VARCHAR"},
    "DimAlertPriority": {"alert_priority": "VARCHAR"},
    "DimAnalysisMethod": {"analysis_method": "VARCHAR"},
    "DimCluster": {"algorithm": "VARCHAR", "cluster_keywords": "VARCHAR", "quality_label": "VARCHAR"},
    "MLModelMetrics": {"algorithm": "VARCHAR", "candidate_k": "VARCHAR", "quality_label": "VARCHAR", "candidate_diagnostics": "VARCHAR"},
    "SnapshotInfo": {"published_from": "DATE", "published_to": "DATE", "data_label": "VARCHAR"},
    "LLMInsights": {"insight_type": "VARCHAR", "insight_title": "VARCHAR", "insight_text": "VARCHAR", "provider": "VARCHAR", "status": "VARCHAR", "snapshot_mode": "VARCHAR", "generated_at": "TIMESTAMP_TZ"},
    "InsightEvidence": {"insight_id": "VARCHAR", "article_key": "VARCHAR"},
    "FactSourceRun": {"scraping_status": "VARCHAR", "generated_at_utc": "TIMESTAMP_TZ"},
    "DimRun": {"run_mode": "VARCHAR", "generated_at_utc": "TIMESTAMP_TZ"},
}


def table_schema(table: str, columns: list[str]) -> dict[str, str]:
    """Devuelve tipos explícitos y rechaza columnas no documentadas."""

    schema: dict[str, str] = {}
    extra = TABLE_EXTRA.get(table, {})
    for column in columns:
        if column in extra:
            schema[column] = extra[column]
        elif column in FLAGS:
            schema[column] = FLAGS[column]
        elif column in TIMESTAMPS:
            schema[column] = TIMESTAMPS[column]
        elif column in NUMBERS:
            schema[column] = NUMBERS[column]
        elif column in FLOATS:
            schema[column] = "FLOAT"
        elif column in COMMON_TEXT:
            schema[column] = COMMON_TEXT[column]
        else:
            raise ValueError(f"Columna no documentada en esquema Snowflake: {table}.{column}")
    return schema
