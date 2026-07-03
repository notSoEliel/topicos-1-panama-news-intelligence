"""Orquestador: demo/offline explicito o scraping vivo + analisis."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import pandas as pd

from src.analysis.llm import enrich_articles
from src.analysis.semantic import add_semantic_features
from src.ingestion.run_scrapy import run_live_scraping


ROOT = Path(__file__).resolve().parents[1]


@dataclass
class PipelineResult:
    df: pd.DataFrame
    trace: list[str]
    mode: str
    analysis_mode: str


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
    records = df.to_dict("records")
    enriched = enrich_articles(records, prefer_groq=use_groq, allow_ollama=allow_ollama, progress=progress)
    report("NLP semantico: calculando TF-IDF, similitud coseno y clusters.")
    analyzed = add_semantic_features(pd.DataFrame(enriched))
    methods = sorted(set(analyzed.get("analysis_method", pd.Series(dtype=str)).dropna().astype(str)))
    analysis_mode = ", ".join(methods) if methods else "desconocido"
    report(f"Analisis: {analysis_mode}")
    report("NLP semantico: TF-IDF, similitud coseno y clustering aplicados.")
    return PipelineResult(df=analyzed, trace=trace, mode=mode, analysis_mode=analysis_mode)
