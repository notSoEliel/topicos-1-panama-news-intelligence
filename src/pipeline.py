"""Orquestador: demo/offline explicito o scraping vivo + analisis."""

from __future__ import annotations

from dataclasses import dataclass, field
import json
import os
from pathlib import Path
from typing import Callable

import pandas as pd

from src.analysis.llm import enrich_articles, generate_executive_insight
from src.analysis.semantic import analyze_semantics
from src.ingestion.run_scrapy import run_live_scraping
from src.powerbi.export import build_powerbi_package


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


def load_demo_dataset() -> pd.DataFrame:
    path = ROOT / "data" / "demo" / "noticias_demo.csv"
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)


def run_pipeline(
    source_keys: list[str] | None = None,
    limit_per_source: int = 10,
    demo_offline: bool = True,
    use_groq: bool = True,
    allow_ollama: bool = True,
    export_powerbi: bool = True,
    progress: Callable[[str], None] | None = None,
) -> PipelineResult:
    def report(message: str) -> None:
        trace.append(message)
        if progress:
            progress(message)

    trace = ["Pipeline: inicio Panama News Intelligence Semestral"]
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
        report(f"Scrapy: iniciando {source_count or 'todas las'} fuentes con limite {limit_per_source} URLs por fuente.")
        df = run_live_scraping(source_keys=source_keys, limit_per_source=limit_per_source)
        mode = "live scraping"
        report(f"Scrapy: {len(df)} articulos extraidos.")

    if df.empty:
        report("Pipeline: sin datos disponibles para analizar.")
        return PipelineResult(df=df, trace=trace, mode=mode, analysis_mode="sin datos")

    provider = "Groq" if use_groq else "heuristica local"
    fallback = " con Ollama fallback" if allow_ollama else ""
    report(f"Analisis: iniciando clasificacion con {provider}{fallback}.")
    if use_groq and not os.getenv("GROQ_API_KEY"):
        report("Groq: GROQ_API_KEY no configurada; se documentara el fallback utilizado en cada noticia.")
    records = df.to_dict("records")
    enriched = enrich_articles(records, prefer_groq=use_groq, allow_ollama=allow_ollama, progress=progress)
    report("ML: calculando TF-IDF, similitud coseno y clusters candidatos.")
    analyzed, ml_metrics = analyze_semantics(pd.DataFrame(enriched))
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

    powerbi_manifest = {}
    if export_powerbi:
        report("Power BI: generando snapshot, dimensiones, FactNews y medidas DAX.")
        package = build_powerbi_package(
            analyzed,
            mode=mode,
            ml_metrics=ml_metrics,
            llm_insight=llm_insight,
        )
        powerbi_manifest = package.to_dict()
        report(f"Power BI: paquete listo con {package.row_counts.get('FactNews', 0)} noticias.")

    return PipelineResult(
        df=analyzed,
        trace=trace,
        mode=mode,
        analysis_mode=analysis_mode,
        ml_metrics=ml_metrics,
        llm_insight=llm_insight,
        powerbi_manifest=powerbi_manifest,
    )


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
