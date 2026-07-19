"""Orquestador: demo/offline explicito o scraping vivo + analisis."""

from __future__ import annotations

from dataclasses import dataclass, field
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable
from uuid import uuid4

import pandas as pd

from src.analysis.llm import enrich_articles, generate_executive_insight
from src.analysis.semantic import analyze_semantics
from src.ingestion.run_scrapy import run_live_scraping
from src.powerbi.export import build_powerbi_package
from src.run_store import archive_run
from src.identity import article_key
from src.analysis.contracts import validate_risk_frame


ROOT = Path(__file__).resolve().parents[1]


@dataclass
class PipelineResult:
    df: pd.DataFrame
    trace: list[str]
    mode: str
    analysis_mode: str
    ml_metrics: dict = field(default_factory=dict)
    llm_insight: dict = field(default_factory=dict)
    powerbi_manifest: dict = field(default_factory=dict)
    run_id: str = ""
    source_coverage: pd.DataFrame = field(default_factory=pd.DataFrame)
    validation: dict = field(default_factory=dict)


def load_demo_dataset() -> pd.DataFrame:
    path = ROOT / "data" / "demo" / "noticias_demo.csv"
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)


def run_pipeline(
    source_keys: list[str] | None = None,
    limit_per_source: int = 10,
    demo_offline: bool = False,
    use_groq: bool = True,
    allow_ollama: bool = True,
    export_powerbi: bool = True,
    window_hours: int = 72,
    run_id: str | None = None,
    progress: Callable[[str], None] | None = None,
) -> PipelineResult:
    run_id = run_id or _new_run_id()
    def report(message: str) -> None:
        trace.append(message)
        if progress:
            progress(message)

    trace = [f"Pipeline: inicio Panama News Intelligence Semestral ({run_id})"]
    if progress:
        progress("Preparando configuracion del pipeline")
    if demo_offline:
        report("Modo demo/offline explicito: cargando data/demo/noticias_demo.csv; no se ocultan fallas de scraping.")
        df = load_demo_dataset()
        mode = "demo/offline"
        report(f"Dataset demo: {len(df)} noticias cargadas.")
    else:
        report("Modo live scraping: Scrapy usara robots.txt, sitemaps auditados y spiders especificos.")
        source_count = len(source_keys or [])
        report(f"Scrapy: iniciando {source_count or 'todas las'} fuentes, ventana {window_hours}h y limite {limit_per_source} URLs por fuente.")
        df = run_live_scraping(source_keys=source_keys, limit_per_source=limit_per_source, window_hours=window_hours)
        mode = "live scraping"
        report(f"Scrapy: {len(df)} articulos extraidos.")

    if df.empty:
        report("Pipeline: sin datos disponibles para analizar.")
        source_coverage = _coverage_from_frame(df, source_keys=source_keys, window_hours=window_hours, mode=mode)
        validation = _validate_result(df, source_coverage)
        report(f"Validacion: publicacion bloqueada ({_failed_checks(validation)}).")
        result = PipelineResult(
            df=df,
            trace=trace,
            mode=mode,
            analysis_mode="sin datos",
            run_id=run_id,
            source_coverage=source_coverage,
            validation=validation,
        )
        if mode == "live scraping":
            archive_run(result)
        return result

    df = df.copy()
    df["pipeline_run_id"] = run_id
    source_coverage = _coverage_from_frame(df, source_keys=source_keys, window_hours=window_hours, mode=mode)
    report(f"Cobertura: {int((source_coverage['articles_extracted'] > 0).sum())}/{len(source_coverage)} fuentes con datos.")

    provider = "Groq" if use_groq else "heuristica local"
    fallback = " con Ollama fallback" if allow_ollama else ""
    report(f"Analisis: iniciando clasificacion con {provider}{fallback}.")
    if use_groq and not os.getenv("GROQ_API_KEY"):
        report("Groq: GROQ_API_KEY no configurada; se documentara el fallback utilizado en cada noticia.")
    records = df.to_dict("records")
    enriched = enrich_articles(records, prefer_groq=use_groq, allow_ollama=allow_ollama, progress=report)
    report("ML: calculando TF-IDF, similitud coseno y clusters candidatos.")
    analyzed, ml_metrics = analyze_semantics(pd.DataFrame(enriched))
    analyzed["article_key"] = [
        article_key(row.get("canonical_url") or row.get("url"), f"{row.get('source_key', '')}|{row.get('title', '')}")
        for _, row in analyzed.iterrows()
    ]
    if export_powerbi:
        _write_ml_evidence(analyzed, ml_metrics)
    methods = sorted(set(analyzed.get("analysis_method", pd.Series(dtype=str)).dropna().astype(str)))
    analysis_mode = ", ".join(methods) if methods else "desconocido"
    report(f"Analisis: {analysis_mode}")
    report(
        f"ML: KMeans selecciono k={ml_metrics.get('selected_k')} con silhouette={ml_metrics.get('silhouette_score')}."
    )
    report("NLP semantico: TF-IDF, similitud coseno y clustering aplicados.")
    llm_insight = generate_executive_insight(
        analyzed,
        prefer_groq=use_groq,
        allow_ollama=allow_ollama,
    )
    if export_powerbi:
        _write_llm_evidence(llm_insight)
    report(
        f"LLM: lectura ejecutiva generada con {llm_insight.get('provider', 'desconocido')}."
    )

    result = PipelineResult(
        df=analyzed,
        trace=trace,
        mode=mode,
        analysis_mode=analysis_mode,
        ml_metrics=ml_metrics,
        llm_insight=llm_insight,
        powerbi_manifest={},
        run_id=run_id,
        source_coverage=source_coverage,
        validation=_validate_result(analyzed, source_coverage),
    )
    if mode == "live scraping":
        archive_run(result)
    if export_powerbi:
        from src.run_store import publish_run

        report("Power BI: publicando snapshot validado, dimensiones, FactNews y medidas DAX.")
        result.powerbi_manifest = publish_run(result)
        report(f"Power BI: paquete publicado con {len(analyzed)} noticias.")
    return result


def _new_run_id() -> str:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return f"RUN-{stamp}-{uuid4().hex[:8]}"


def _coverage_from_frame(
    df: pd.DataFrame,
    *,
    source_keys: list[str] | None,
    window_hours: int,
    mode: str,
) -> pd.DataFrame:
    existing = df.attrs.get("source_coverage", [])
    if existing:
        return pd.DataFrame(existing)
    source_series = df["source_key"] if "source_key" in df.columns else pd.Series(index=df.index, dtype=str)
    keys = list(source_keys or sorted(source_series.dropna().astype(str).unique()))
    rows = []
    now = pd.Timestamp.now(tz="UTC")
    for source_key in keys:
        source_frame = df[source_series.eq(source_key)]
        date_values = source_frame.get("published_at_utc", source_frame.get("published_at", pd.Series(dtype=str)))
        published = pd.to_datetime(date_values, errors="coerce", utc=True)
        latest = published.max() if len(published) else pd.NaT
        oldest = published.min() if len(published) else pd.NaT
        age = None if pd.isna(latest) else round((now - latest).total_seconds() / 3600, 2)
        rows.append(
            {
                "source_key": source_key,
                "articles_extracted": int(len(source_frame)),
                "latest_article_at_utc": latest.isoformat() if not pd.isna(latest) else "",
                "oldest_article_at_utc": oldest.isoformat() if not pd.isna(oldest) else "",
                "freshness_hours": age,
                "window_hours": window_hours,
                "is_stale": bool(mode == "live scraping" and (age is None or age > window_hours)),
                "scraping_status": "ok" if len(source_frame) else "sin datos recientes",
            }
        )
    return pd.DataFrame(rows)


def _validate_result(df: pd.DataFrame, coverage: pd.DataFrame) -> dict:
    dates = pd.to_datetime(df.get("published_at", pd.Series(dtype=str)), errors="coerce")
    methods = df.get("analysis_method", pd.Series(dtype=str)).astype(str)
    checks = {
        "has_rows": bool(len(df)),
        "unique_article_urls": bool(df.get("canonical_url", pd.Series(dtype=str)).astype(str).is_unique),
        "valid_dates": bool(dates.notna().all()) if len(df) else False,
        "coverage_rows": bool(len(coverage)),
        "analysis_method_recorded": bool(methods.str.len().gt(0).all()) if len(df) else False,
    }
    risk_valid, risk_errors = validate_risk_frame(df)
    checks["risk_contract_version"] = risk_valid and not risk_errors
    checks["risk_components_in_range"] = risk_valid
    return {"checks": checks, "risk_contract_errors": risk_errors, "publishable": all(checks.values())}


def _failed_checks(validation: dict) -> str:
    failed = [name for name, passed in validation.get("checks", {}).items() if not passed]
    return ", ".join(failed) or "ninguno"


def _write_ml_evidence(df: pd.DataFrame, metrics: dict) -> None:
    output = ROOT / "data" / "analysis"
    output.mkdir(parents=True, exist_ok=True)
    (output / "ml_metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")
    columns = [
        column
        for column in [
            "article_key", "title", "source", "cluster_id", "cluster_label", "cluster_keywords",
            "semantic_score", "is_possible_duplicate",
        ]
        if column in df.columns
    ]
    df[columns].to_csv(output / "cluster_assignments.csv", index=False, encoding="utf-8-sig")


def _write_llm_evidence(insight: dict) -> None:
    output = ROOT / "data" / "analysis"
    output.mkdir(parents=True, exist_ok=True)
    (output / "llm_insights.json").write_text(
        json.dumps(insight, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
