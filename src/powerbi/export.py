"""Construccion reproducible del modelo estrella y paquete Power BI."""

from __future__ import annotations

import hashlib
import json
import re
import argparse
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.worksheet.table import Table, TableStyleInfo

from src.ingestion.sources import APPROVED_SOURCES
from src.identity import article_key, observation_key
from src.normalize import clean_text, normalize_author


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT_DIR = ROOT / "data" / "powerbi"
MODEL_RELATIONSHIPS = [
    {"from_table": "DimDate", "from_column": "date_key", "to_table": "FactNews", "to_column": "date_key"},
    {"from_table": "DimSource", "from_column": "source_key", "to_table": "FactNews", "to_column": "source_key"},
    {"from_table": "DimCategory", "from_column": "category_key", "to_table": "FactNews", "to_column": "category_key"},
    {"from_table": "DimSentiment", "from_column": "sentiment_key", "to_table": "FactNews", "to_column": "sentiment_key"},
    {"from_table": "DimCriticality", "from_column": "criticality_key", "to_table": "FactNews", "to_column": "criticality_key"},
    {"from_table": "DimAlertPriority", "from_column": "alert_priority_key", "to_table": "FactNews", "to_column": "alert_priority_key"},
    {"from_table": "DimCluster", "from_column": "cluster_key", "to_table": "FactNews", "to_column": "cluster_key"},
    {"from_table": "DimAnalysisMethod", "from_column": "analysis_method_key", "to_table": "FactNews", "to_column": "analysis_method_key"},
    {"from_table": "DimRun", "from_column": "pipeline_run_id", "to_table": "FactNews", "to_column": "pipeline_run_id"},
    {"from_table": "DimRun", "from_column": "pipeline_run_id", "to_table": "FactSourceRun", "to_column": "pipeline_run_id"},
    {"from_table": "DimSource", "from_column": "source_key", "to_table": "FactSourceRun", "to_column": "source_key"},
]


@dataclass
class PowerBIPackageResult:
    output_dir: str
    workbook_path: str
    files: list[str]
    row_counts: dict[str, int]
    snapshot_mode: str
    generated_at: str

    def to_dict(self) -> dict:
        return {
            "output_dir": self.output_dir,
            "workbook_path": self.workbook_path,
            "files": self.files,
            "row_counts": self.row_counts,
            "snapshot_mode": self.snapshot_mode,
            "generated_at": self.generated_at,
        }


def build_powerbi_package(
    df: pd.DataFrame,
    *,
    mode: str = "live scraping",
    ml_metrics: dict | None = None,
    llm_insight: dict | None = None,
    run_id: str = "legacy",
    window_hours: int = 72,
    source_coverage: pd.DataFrame | None = None,
    run_history: list[dict] | None = None,
    output_dir: str | Path | None = None,
    snapshot_at: str | None = None,
) -> PowerBIPackageResult:
    """Exporta un snapshot completo con una FactNews y dimensiones relacionadas."""

    output = Path(output_dir) if output_dir else DEFAULT_OUTPUT_DIR
    output.mkdir(parents=True, exist_ok=True)
    generated_at = snapshot_at or datetime.now(timezone.utc).isoformat(timespec="seconds")
    ml_metrics = ml_metrics or {}
    llm_insight = llm_insight or {}

    fact_history = _fact_news(df)
    fact_history["is_latest_published"] = fact_history["pipeline_run_id"].eq(run_id)
    fact = fact_history[fact_history["pipeline_run_id"].eq(run_id)].copy() if not fact_history.empty else fact_history
    if fact.empty and run_id == "legacy":
        fact = fact_history.copy()
        fact["is_latest_published"] = True
    latest_fact = fact.copy()
    dimensions = _dimensions(latest_fact, mode, generated_at, ml_metrics)
    tables = {"FactNews": fact, **dimensions}
    tables["MLModelMetrics"] = _ml_metrics_table(ml_metrics, run_id)
    tables["DimRun"] = _run_table(run_id, mode, generated_at, window_hours, run_history)
    tables["FactSourceRun"] = _source_run_table(source_coverage, run_id, generated_at)
    tables["SnapshotInfo"] = _snapshot_table(latest_fact, mode, generated_at, run_id, window_hours)
    tables["LLMInsights"] = _llm_insights_table(llm_insight, mode, generated_at, len(latest_fact), run_id)

    files = []
    row_counts = {}
    for table_name, frame in tables.items():
        path = output / f"{table_name}.csv"
        frame.to_csv(path, index=False, encoding="utf-8-sig")
        files.append(str(path))
        row_counts[table_name] = int(len(frame))

    workbook_path = output / "panama_news_powerbi.xlsx"
    _write_workbook(tables, workbook_path)
    files.append(str(workbook_path))

    history_path = output / "FactNewsHistory.csv"
    fact_history.to_csv(history_path, index=False, encoding="utf-8-sig")
    files.append(str(history_path))

    manifest_path = output / "manifest.json"
    manifest_path.write_text(
        json.dumps(
            {
                "snapshot_mode": mode,
                "generated_at": generated_at,
                "workbook": workbook_path.name,
                "theme": "panama_news_theme.json",
                "tables": row_counts,
                "model": "FactNews + dimensiones 1:*",
                "latest_run_id": run_id,
                "history_run_count": int(len(tables["DimRun"])),
                "history_artifacts": {"FactNewsHistory": history_path.name},
                "relationships": MODEL_RELATIONSHIPS,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    files.append(str(manifest_path))

    return PowerBIPackageResult(
        output_dir=str(output),
        workbook_path=str(workbook_path),
        files=files,
        row_counts=row_counts,
        snapshot_mode=mode,
        generated_at=generated_at,
    )


def _text_series(frame: pd.DataFrame, column: str, fallback: object = "", default: str | None = None) -> pd.Series:
    values = frame[column] if column in frame else fallback
    if not isinstance(values, pd.Series):
        values = pd.Series(values, index=frame.index)
    values = values.reindex(frame.index).fillna("")
    if default is not None:
        values = values.mask(values.astype(str).str.strip().eq(""), default)
    return values.astype(str)


def _parse_datetime_column(frame: pd.DataFrame, column: str, *, fallback: str | None = None) -> pd.Series:
    """Parsea columnas con timestamps mixtos sin perder filas por inferencia de formato."""

    values = frame[column] if column in frame else pd.Series(index=frame.index, dtype="object")
    values = values.reindex(frame.index)
    if fallback and fallback in frame:
        fallback_values = frame[fallback].reindex(frame.index)
        missing = values.isna() | values.astype(str).str.strip().isin({"", "nan", "NaT", "None"})
        values = values.where(~missing, fallback_values)
    return pd.to_datetime(values, format="mixed", errors="coerce", utc=True)


def _fact_news(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(
            columns=[
                "article_key", "observation_key", "pipeline_run_id", "date_key", "source_key", "category_key", "sentiment_key",
                "criticality_key", "cluster_key", "analysis_method_key", "title", "url",
                "canonical_url", "published_at", "published_at_utc", "published_at_panama", "author", "section", "summary", "topics",
                "is_latest_published",
                "cluster_label", "cluster_keywords", "severity_score", "urgency_score", "panama_relevance_score",
                "affected_scope_score", "novelty_score", "max_duplicate_similarity", "alert_priority",
                "alert_priority_key", "has_priority_alert", "requires_human_review",
                "extraction_method", "analysis_method", "analysis_reason", "alert_reason",
                "article_count", "risk_score", "sentiment_score",
                "semantic_score", "word_count", "is_possible_duplicate", "has_critical_alert",
                "extraction_completeness", "source_name", "category_name", "sentiment_name",
                "criticality_name", "analysis_provider", "news_count", "risk_index",
                "critical_alert", "critical_alert_value", "negative_sentiment", "negative_sentiment_value",
                "extraction_quality",
            ]
        )

    fact = df.copy().reset_index(drop=True)
    fact["published_at_utc"] = _parse_datetime_column(fact, "published_at_utc", fallback="published_at")
    fact["published_at_panama"] = _parse_datetime_column(fact, "published_at_panama", fallback="published_at_utc")
    fact["published_at"] = _parse_datetime_column(fact, "published_at", fallback="published_at_utc")
    fact["date_key"] = pd.to_numeric(fact["published_at_panama"].dt.strftime("%Y%m%d"), errors="coerce").astype("Int64")
    fact["pipeline_run_id"] = _text_series(fact, "pipeline_run_id", "legacy", default="legacy")
    fact["source_key"] = _text_series(fact, "source_key", fact.get("source", ""))
    fact["category_key"] = _text_series(fact, "category", fact.get("category_original", "General"), default="General")
    fact["sentiment_key"] = _text_series(fact, "sentiment", "neutral", default="neutral").str.lower()
    fact["criticality_key"] = _text_series(fact, "criticality", "bajo", default="bajo").str.lower()
    fact["cluster_key"] = pd.to_numeric(fact.get("cluster_id", 0), errors="coerce").fillna(0).astype(int)
    fact["analysis_method_key"] = fact.get("analysis_method", "heuristic_fallback").map(_analysis_group)
    fact["title"] = fact.get("title", "").fillna("").map(clean_text)
    fact["url"] = fact.get("url", "").fillna("").map(clean_text)
    fact["canonical_url"] = _text_series(fact, "canonical_url", fact["url"]).map(clean_text)
    fact["article_key"] = [
        str(row.article_key) if str(row.get("article_key", "")).strip() not in {"", "nan", "None"}
        else article_key(row.canonical_url or row.url, f"{row.source_key}-{row.title}")
        for _, row in fact.iterrows()
    ]
    fact["observation_key"] = [
        observation_key(row.pipeline_run_id, row.article_key, index)
        for index, row in fact.iterrows()
    ]
    fact["published_at"] = fact["published_at"].dt.strftime("%Y-%m-%dT%H:%M:%S%z")
    fact["published_at_utc"] = fact["published_at_utc"].dt.strftime("%Y-%m-%dT%H:%M:%S%z")
    fact["published_at_panama"] = fact["published_at_panama"].dt.strftime("%Y-%m-%dT%H:%M:%S%z")
    fact["author"] = _text_series(fact, "author", "No identificado").map(normalize_author)
    fact["section"] = fact.get("category_original", "General").fillna("General").map(clean_text)
    fact["summary"] = fact.get("summary", fact.get("description", "")).fillna("").map(clean_text)
    fact["topics"] = fact.get("topics_text", "").fillna("").map(clean_text)
    fact["cluster_label"] = fact.get("cluster_label", "Cluster tematico").fillna("Cluster tematico").map(clean_text)
    fact["cluster_keywords"] = fact.get("cluster_keywords", fact["topics"]).fillna(fact["topics"]).map(clean_text)
    fact["extraction_method"] = fact.get("extraction_method", "").fillna("").map(clean_text)
    fact["analysis_method"] = fact.get("analysis_method", "").fillna("").map(clean_text)
    fact["analysis_reason"] = fact.get("analysis_reason", "").fillna("").map(clean_text)
    fact["alert_reason"] = fact.get("alert_reason", "").fillna("").map(clean_text)
    for field in ["severity_score", "urgency_score", "panama_relevance_score", "affected_scope_score", "novelty_score", "max_duplicate_similarity"]:
        fact[field] = pd.to_numeric(fact.get(field, 0), errors="coerce").fillna(0)
    fact["alert_priority"] = _text_series(fact, "alert_priority", "informativa", default="informativa")
    fact["alert_priority_key"] = fact["alert_priority"]
    fact["has_priority_alert"] = fact.get("has_priority_alert", fact["alert_priority"].isin({"P1", "P2"})).fillna(False).astype(bool)
    fact["requires_human_review"] = fact.get("requires_human_review", fact["has_priority_alert"]).fillna(False).astype(bool)
    fact["article_count"] = 1
    fact["risk_score"] = pd.to_numeric(fact.get("risk_score", 0), errors="coerce").fillna(0).clip(0, 100)
    fact["sentiment_score"] = pd.to_numeric(fact.get("sentiment_score", 0), errors="coerce").fillna(0).clip(-1, 1)
    fact["semantic_score"] = pd.to_numeric(fact.get("semantic_score", 0), errors="coerce").fillna(0).clip(0, 1)
    fact["word_count"] = pd.to_numeric(fact.get("word_count", 0), errors="coerce").fillna(0).astype(int)
    fact["is_possible_duplicate"] = fact.get("is_possible_duplicate", False).fillna(False).astype(bool)
    fact["has_critical_alert"] = fact["has_priority_alert"]
    completeness_fields = ["title", "published_at", "canonical_url", "description", "text"]
    present = pd.DataFrame(
        {
            field: fact.get(field, pd.Series("", index=fact.index)).fillna("").astype(str).str.strip().ne("")
            for field in completeness_fields
        }
    )
    fact["extraction_completeness"] = (present.mean(axis=1) * 100).round(1)
    source_names = {key: source.name for key, source in APPROVED_SOURCES.items()}
    fact["source_name"] = fact["source_key"].map(source_names).fillna(fact["source_key"])
    fact["category_name"] = fact["category_key"]
    fact["sentiment_name"] = fact["sentiment_key"]
    fact["criticality_name"] = fact["criticality_key"]
    fact["analysis_provider"] = fact["analysis_method_key"]
    fact["news_count"] = fact["article_count"]
    fact["risk_index"] = fact["risk_score"]
    fact["critical_alert"] = fact["has_critical_alert"]
    fact["critical_alert_value"] = fact["has_critical_alert"].astype(int)
    fact["negative_sentiment"] = fact["sentiment_key"].eq("negativo")
    fact["negative_sentiment_value"] = fact["negative_sentiment"].astype(int)
    fact["extraction_quality"] = fact["extraction_completeness"]
    columns = [
        "article_key", "observation_key", "pipeline_run_id", "date_key", "source_key", "category_key", "sentiment_key",
        "criticality_key", "cluster_key", "analysis_method_key", "title", "url",
        "canonical_url", "published_at", "published_at_utc", "published_at_panama", "author", "section", "summary", "topics",
        "cluster_label", "cluster_keywords", "severity_score", "urgency_score", "panama_relevance_score",
        "affected_scope_score", "novelty_score", "max_duplicate_similarity", "alert_priority",
        "alert_priority_key", "has_priority_alert", "requires_human_review",
        "extraction_method", "analysis_method", "analysis_reason", "alert_reason",
        "article_count", "risk_score", "sentiment_score",
        "semantic_score", "word_count", "is_possible_duplicate", "has_critical_alert",
        "extraction_completeness", "source_name", "category_name", "sentiment_name",
        "criticality_name", "analysis_provider", "news_count", "risk_index", "critical_alert",
        "critical_alert_value", "negative_sentiment", "negative_sentiment_value", "extraction_quality",
    ]
    return fact[columns]


def _dimensions(fact: pd.DataFrame, mode: str, generated_at: str, ml_metrics: dict) -> dict[str, pd.DataFrame]:
    dates = pd.to_datetime(fact.get("published_at_panama", pd.Series(dtype=str)), errors="coerce", utc=True).dropna()
    if len(dates):
        date_range = pd.date_range(dates.min().normalize(), dates.max().normalize(), freq="D")
        date_dim = pd.DataFrame({"date": date_range})
        date_dim["date_key"] = date_dim["date"].dt.strftime("%Y%m%d").astype(int)
        date_dim["year"] = date_dim["date"].dt.year
        date_dim["quarter"] = "T" + date_dim["date"].dt.quarter.astype(str)
        date_dim["month"] = date_dim["date"].dt.month
        date_dim["month_name"] = date_dim["date"].dt.month_name()
        date_dim["week"] = date_dim["date"].dt.isocalendar().week.astype(int)
        date_dim["day"] = date_dim["date"].dt.day
        date_dim["date"] = date_dim["date"].dt.strftime("%Y-%m-%d")
        date_dim = date_dim[["date_key", "date", "year", "quarter", "month", "month_name", "week", "day"]]
    else:
        date_dim = pd.DataFrame(columns=["date_key", "date", "year", "quarter", "month", "month_name", "week", "day"])

    audit = _load_audit()
    counts = fact["source_key"].value_counts().to_dict() if not fact.empty else {}
    source_rows = []
    for key, source in APPROVED_SOURCES.items():
        audit_row = audit.loc[audit["key"].eq(key)].iloc[0].to_dict() if not audit.loc[audit["key"].eq(key)].empty else {}
        source_rows.append(
            {
                "source_key": key,
                "source": source.name,
                "base_url": source.base_url,
                "robots_url": audit_row.get("robots_url", f"{source.base_url}/robots.txt"),
                "sitemap_url": source.sitemap_url,
                "audit_score": float(audit_row.get("score", 0) or 0),
                "robots_allowed": bool(audit_row.get("robots_allowed", False)),
                "recommendation": audit_row.get("recommendation", "incluir"),
                "final_selection": str(audit_row.get("final_selection", False)).strip().lower() in {"true", "1", "yes", "si", "sí"},
                "final_selection_reason": audit_row.get("final_selection_reason", ""),
                "selected_in_snapshot": key in counts,
                "articles_in_snapshot": int(counts.get(key, 0)),
                "source_status": "con datos" if key in counts else "sin datos en snapshot",
            }
        )

    categories = sorted(fact["category_key"].dropna().astype(str).unique()) if not fact.empty else []
    category_dim = pd.DataFrame({"category_key": categories, "category": categories})
    sentiments = ["positivo", "neutral", "negativo"]
    sentiment_dim = pd.DataFrame({"sentiment_key": sentiments, "sentiment": sentiments})
    criticalities = ["bajo", "moderado", "alto", "critico"]
    criticality_dim = pd.DataFrame({"criticality_key": criticalities, "criticality": criticalities})
    priorities = ["P1", "P2", "P3", "informativa"]
    priority_dim = pd.DataFrame({"alert_priority_key": priorities, "alert_priority": priorities})
    methods = ["Groq", "Ollama", "Heuristica"]
    method_dim = pd.DataFrame({"analysis_method_key": methods, "analysis_method": methods})

    if fact.empty:
        cluster_dim = pd.DataFrame(columns=["cluster_key", "cluster_label", "cluster_keywords", "articles", "average_risk", "algorithm", "selected_k", "silhouette_score"])
    else:
        cluster_dim = (
            fact.groupby(["cluster_key"], as_index=False)
            .agg(
                articles=("article_key", "count"),
                average_risk=("risk_score", "mean"),
            )
            .assign(
                cluster_label=lambda frame: frame["cluster_key"].map(
                    fact.groupby("cluster_key")["cluster_label"].first().to_dict()
                ),
                cluster_keywords=lambda frame: frame["cluster_key"].map(
                    fact.groupby("cluster_key")["cluster_keywords"].first().to_dict()
                ),
                algorithm=ml_metrics.get("algorithm", "KMeans"),
                selected_k=ml_metrics.get("selected_k", 0),
                silhouette_score=ml_metrics.get("silhouette_score"),
            )
        )
        cluster_dim["average_risk"] = cluster_dim["average_risk"].round(2)

    audit_source_dim = pd.DataFrame(source_rows)
    return {
        "DimDate": date_dim,
        "DimSource": audit_source_dim,
        "DimCategory": category_dim,
        "DimSentiment": sentiment_dim,
        "DimCriticality": criticality_dim,
        "DimAlertPriority": priority_dim,
        "DimCluster": cluster_dim,
        "DimAnalysisMethod": method_dim,
    }


def _ml_metrics_table(metrics: dict, run_id: str = "") -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "algorithm": metrics.get("algorithm", "KMeans"),
                "selected_k": metrics.get("selected_k", 0),
                "silhouette_score": metrics.get("silhouette_score"),
                "inertia": metrics.get("inertia"),
                "n_samples": metrics.get("n_samples", 0),
                "n_features": metrics.get("n_features", 0),
                "candidate_k": ", ".join(map(str, metrics.get("candidate_k", []))),
                "quality_label": metrics.get("quality_label", "no evaluable"),
                "pipeline_run_id": run_id,
            }
        ]
    )


def _llm_insights_table(insight: dict, mode: str, generated_at: str, article_count: int, run_id: str) -> pd.DataFrame:
    provider = str(insight.get("provider", "sin proveedor"))
    status = str(insight.get("status", "sin generar"))
    evidence_keys = [str(value) for value in insight.get("evidence_article_keys", []) if str(value).strip()]
    rows = [
        {
            "insight_type": "Resumen ejecutivo",
            "insight_title": str(insight.get("headline", "Lectura ejecutiva")),
            "insight_text": str(insight.get("executive_summary", "")),
            "metric_value": "",
        },
        {
            "insight_type": "Indicador",
            "insight_title": "Fuente con mayor riesgo promedio",
            "insight_text": str(insight.get("top_risk_source", "N/D")),
            "metric_value": "",
        },
        {
            "insight_type": "Indicador",
            "insight_title": "Tema dominante",
            "insight_text": str(insight.get("top_topic", "N/D")),
            "metric_value": "",
        },
        {
            "insight_type": "Indicador",
            "insight_title": "Alertas críticas detectadas",
            "insight_text": "",
            "metric_value": str(insight.get("critical_alerts", 0)),
        },
    ]
    for index, question in enumerate(insight.get("recommended_questions", [])[:3], start=1):
        rows.append(
            {
                "insight_type": "Pregunta sugerida",
                "insight_title": f"Pregunta {index}",
                "insight_text": str(question),
                "metric_value": "",
            }
        )
    return pd.DataFrame(
        [
            {
                **row,
                "evidence_count": len(evidence_keys),
                "evidence_article_keys": ", ".join(evidence_keys),
                "provider": provider,
                "status": status,
                "snapshot_mode": mode,
                "pipeline_run_id": run_id,
                "generated_at": generated_at,
            }
            for row in rows
        ]
    )


def _snapshot_table(fact: pd.DataFrame, mode: str, generated_at: str, run_id: str, window_hours: int) -> pd.DataFrame:
    dates = pd.to_datetime(fact.get("published_at_panama", pd.Series(dtype=str)), errors="coerce", utc=True)
    return pd.DataFrame(
        [
            {
                "snapshot_mode": mode,
                "pipeline_run_id": run_id,
                "generated_at": generated_at,
                "window_hours": window_hours,
                "article_count": int(len(fact)),
                "source_count": int(fact["source_key"].nunique()) if not fact.empty else 0,
                "published_from": dates.min().strftime("%Y-%m-%d") if dates.notna().any() else "",
                "published_to": dates.max().strftime("%Y-%m-%d") if dates.notna().any() else "",
                "data_label": "demo/offline explicito" if "demo" in mode else "snapshot live scraping",
            }
        ]
    )


def _run_table(run_id: str, mode: str, generated_at: str, window_hours: int, history: list[dict] | None = None) -> pd.DataFrame:
    rows = list(history or [])
    if not any(row.get("pipeline_run_id") == run_id for row in rows):
        rows.append({"pipeline_run_id": run_id, "run_mode": mode, "generated_at_utc": generated_at, "window_hours": window_hours})
    frame = pd.DataFrame(rows)
    for column, default in [("pipeline_run_id", run_id), ("run_mode", mode), ("generated_at_utc", generated_at), ("window_hours", window_hours)]:
        if column not in frame:
            frame[column] = default
    frame["is_latest_published"] = frame["pipeline_run_id"].eq(run_id)
    return frame[["pipeline_run_id", "run_mode", "generated_at_utc", "window_hours", "is_latest_published"]].drop_duplicates("pipeline_run_id")


def _source_run_table(coverage: pd.DataFrame | None, run_id: str, generated_at: str) -> pd.DataFrame:
    if coverage is None or coverage.empty:
        return pd.DataFrame(columns=["pipeline_run_id", "source_key", "articles_extracted", "latest_article_at_utc", "oldest_article_at_utc", "freshness_hours", "window_hours", "is_stale", "scraping_status", "generated_at_utc"])
    result = coverage.copy()
    if "pipeline_run_id" not in result:
        result.insert(0, "pipeline_run_id", run_id)
    if "generated_at_utc" not in result:
        result["generated_at_utc"] = generated_at
    return result


def _load_audit() -> pd.DataFrame:
    path = ROOT / "data" / "audit" / "source_scores.csv"
    if not path.exists():
        return pd.DataFrame(columns=["key", "score", "robots_url", "robots_allowed", "recommendation"])
    audit = pd.read_csv(path)
    rename = {"source_key": "key", "robots_allowed": "robots_allowed"}
    audit = audit.rename(columns=rename)
    if "robots_allowed" in audit:
        audit["robots_allowed"] = audit["robots_allowed"].map(
            lambda value: str(value).strip().lower() in {"true", "1", "yes", "si", "sí"}
        )
    for column in ["key", "score", "robots_url", "robots_allowed", "recommendation"]:
        if column not in audit:
            audit[column] = False if column == "robots_allowed" else ""
    return audit


def _analysis_group(value: object) -> str:
    text = str(value or "").lower()
    if text.startswith("groq"):
        return "Groq"
    if text.startswith("ollama"):
        return "Ollama"
    return "Heuristica"


def _stable_key(value: str, index: int) -> str:
    return hashlib.sha1(f"{value}|{index}".encode("utf-8")).hexdigest()[:16]


def _slug(value: object) -> str:
    text = clean_text(value).lower()
    return re.sub(r"[^a-z0-9]+", "_", text).strip("_") or "general"


def _write_workbook(tables: dict[str, pd.DataFrame], path: Path) -> None:
    workbook = Workbook()
    workbook.remove(workbook.active)
    for table_name, frame in tables.items():
        sheet = workbook.create_sheet(title=table_name[:31])
        clean_frame = frame.copy()
        for column in clean_frame.columns:
            if pd.api.types.is_datetime64_any_dtype(clean_frame[column]):
                clean_frame[column] = clean_frame[column].astype(str)
        headers = list(clean_frame.columns)
        sheet.append(headers)
        for row in clean_frame.itertuples(index=False, name=None):
            sheet.append([None if pd.isna(value) else value for value in row])
        if headers and len(clean_frame):
            end_col = _excel_col(len(headers))
            table = Table(displayName=table_name, ref=f"A1:{end_col}{len(clean_frame) + 1}")
            table.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showFirstColumn=False, showLastColumn=False, showRowStripes=True, showColumnStripes=False)
            sheet.add_table(table)
        sheet.freeze_panes = "A2"
        sheet.auto_filter.ref = sheet.dimensions
    workbook.save(path)


def _excel_col(number: int) -> str:
    result = ""
    while number:
        number, remainder = divmod(number - 1, 26)
        result = chr(65 + remainder) + result
    return result


if __name__ == "__main__":
    from src.pipeline import run_pipeline

    parser = argparse.ArgumentParser(description="Genera el paquete reproducible para Power BI.")
    parser.add_argument("--live", action="store_true", help="Ejecuta el scraping live antes de exportar.")
    parser.add_argument("--limit", type=int, default=10, help="Maximo de URLs por fuente.")
    parser.add_argument("--no-groq", action="store_true", help="No intentar Groq aunque exista una clave.")
    parser.add_argument("--no-ollama", action="store_true", help="Desactivar Ollama y usar heuristica si Groq no responde.")
    args = parser.parse_args()
    package = run_pipeline(
        demo_offline=not args.live,
        limit_per_source=args.limit,
        use_groq=not args.no_groq,
        allow_ollama=not args.no_ollama,
    ).powerbi_manifest
    print(json.dumps(package, ensure_ascii=False, indent=2))
