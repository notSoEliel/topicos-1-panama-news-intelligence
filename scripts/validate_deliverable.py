"""Valida el paquete actual sin ejecutar scraping ni llamar a un LLM."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parents[1]
POWERBI = ROOT / "data" / "powerbi"
EXPECTED_SOURCES = {"telemetro", "la_prensa", "panama_america", "mi_diario", "metro_libre"}
EXPECTED_TABLES = {
    "FactNews", "DimDate", "DimSource", "DimCategory", "DimSentiment", "DimCriticality",
    "DimAlertPriority", "DimCluster", "DimAnalysisMethod", "DimRun", "FactSourceRun",
    "MLModelMetrics", "SnapshotInfo", "LLMInsights",
}


def validate() -> list[str]:
    errors: list[str] = []
    manifest = json.loads((POWERBI / "manifest.json").read_text(encoding="utf-8"))
    theme_name = manifest.get("theme")
    if not theme_name or not (POWERBI / theme_name).exists():
        errors.append("tema Power BI ausente o no referenciado")
    else:
        theme = json.loads((POWERBI / theme_name).read_text(encoding="utf-8"))
        if not theme.get("dataColors") or not theme.get("background"):
            errors.append("tema Power BI incompleto")
    tables = set(manifest.get("tables", {}))
    if tables != EXPECTED_TABLES:
        errors.append(f"tablas inesperadas: {sorted(tables ^ EXPECTED_TABLES)}")

    source_scores = pd.read_csv(ROOT / "data" / "audit" / "source_scores.csv")
    selected = set(source_scores.loc[source_scores["final_selection"].astype(str).str.lower().eq("true"), "key"])
    if selected != EXPECTED_SOURCES:
        errors.append(f"fuentes finales: {sorted(selected)}")

    fact = pd.read_csv(POWERBI / "FactNews.csv")
    history_path = POWERBI / "FactNewsHistory.csv"
    history = pd.read_csv(history_path) if history_path.exists() else pd.DataFrame()
    latest_run = manifest.get("latest_run_id")
    latest = fact[fact["pipeline_run_id"].eq(latest_run)]
    if latest.empty:
        errors.append("el latest_run_id no aparece en FactNews")
    if not fact.empty and not fact["is_latest_published"].astype(bool).all():
        errors.append("FactNews contiene filas historicas; debe contener solo el corte actual")
    if history.empty:
        errors.append("FactNewsHistory ausente o vacio")
    elif len(history) < len(fact):
        errors.append("FactNewsHistory es menor que FactNews")
    if not latest.empty and latest["observation_key"].duplicated().any():
        errors.append("observation_key duplicada en el corte actual")

    insight = pd.read_csv(POWERBI / "LLMInsights.csv")
    if insight.empty or int(insight["evidence_count"].max()) <= 0:
        errors.append("LLMInsights no contiene evidencia")

    workbook = load_workbook(POWERBI / "panama_news_powerbi.xlsx", read_only=True)
    if not EXPECTED_TABLES.issubset(set(workbook.sheetnames)):
        errors.append("workbook incompleto")
    if len(manifest.get("relationships", [])) < 10:
        errors.append("manifest sin relaciones suficientes")
    return errors


if __name__ == "__main__":
    failures = validate()
    if failures:
        for failure in failures:
            print(f"ERROR: {failure}")
        raise SystemExit(1)
    print("Paquete Power BI valido: fuentes, tablas, historial, evidencia LLM y relaciones OK.")
