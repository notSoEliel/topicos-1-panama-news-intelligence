"""Valida el paquete actual sin ejecutar scraping ni llamar a un LLM."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.analysis.contracts import RISK_CONTRACT_VERSION, RISK_SCORE_SCALE, RISK_COMPONENTS


ROOT = Path(__file__).resolve().parents[1]
POWERBI = ROOT / "data" / "powerbi"
EXPECTED_SOURCES = {"telemetro", "la_prensa", "panama_america", "mi_diario", "metro_libre"}
EXPECTED_TABLES = {
    "FactNews", "DimDate", "DimSource", "DimCategory", "DimSentiment", "DimCriticality",
    "DimAlertPriority", "DimCluster", "DimAnalysisMethod", "DimRun", "FactSourceRun",
    "MLModelMetrics", "SnapshotInfo", "LLMInsights", "InsightEvidence",
}
FORBIDDEN_FACT_ALIASES = {
    "news_count", "risk_index", "has_critical_alert", "critical_alert", "critical_alert_value",
    "negative_sentiment", "negative_sentiment_value", "extraction_quality", "source_name",
    "category_name", "sentiment_name", "criticality_name", "analysis_provider", "published_at",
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
    forbidden = sorted(FORBIDDEN_FACT_ALIASES.intersection(fact.columns))
    if forbidden:
        errors.append(f"FactNews contiene alias prohibidos: {forbidden}")
    if not fact.empty:
        if not fact.get("risk_contract_version", pd.Series(dtype=str)).astype(str).eq(RISK_CONTRACT_VERSION).all():
            errors.append("FactNews no cumple risk_contract_version")
        if not pd.to_numeric(fact.get("score_scale", pd.Series(dtype=float)), errors="coerce").eq(RISK_SCORE_SCALE).all():
            errors.append("FactNews no cumple score_scale=100")
        for column in RISK_COMPONENTS:
            values = pd.to_numeric(fact.get(column, pd.Series(dtype=float)), errors="coerce")
            if values.isna().any() or not values.between(0, 100).all():
                errors.append(f"FactNews tiene {column} fuera de 0..100")
        if not fact["alert_priority"].isin({"P1", "P2", "P3", "informativa"}).all():
            errors.append("alert_priority contiene valores no contractuales")
        if not fact["has_priority_alert"].eq(fact["alert_priority"].isin({"P1", "P2"})).all():
            errors.append("has_priority_alert no coincide con P1/P2")
        date_values = pd.to_datetime(fact["published_at_panama"], errors="coerce")
        if date_values.isna().any() or not date_values.astype(str).str.contains("-05:00").all():
            errors.append("published_at_panama no conserva zona America/Panama")
        expected_keys = pd.to_numeric(date_values.dt.strftime("%Y%m%d"), errors="coerce")
        if not expected_keys.eq(pd.to_numeric(fact["date_key"], errors="coerce")).all():
            errors.append("date_key no corresponde al día Panamá")
    date_dim = pd.read_csv(POWERBI / "DimDate.csv")
    required_date_columns = {"date_key", "date", "month_name", "year_month", "month_sort", "day_of_week", "day_name", "is_weekend"}
    if not required_date_columns.issubset(date_dim.columns):
        errors.append("DimDate no contiene calendario/ordenamiento completo")
    elif not date_dim["date_key"].is_unique or date_dim["date"].duplicated().any():
        errors.append("DimDate contiene fechas duplicadas")
    elif len(date_dim) >= 365:
        dates = pd.to_datetime(date_dim["date"], errors="coerce")
        if dates.isna().any() or (dates.diff().dropna() != pd.Timedelta(days=1)).any():
            errors.append("DimDate no es continua")
        if not set(date_dim["month_name"].astype(str)).issubset({"enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"}):
            errors.append("DimDate contiene nombres de mes no españoles")

    insight = pd.read_csv(POWERBI / "LLMInsights.csv")
    if insight.empty or int(insight["evidence_count"].max()) <= 0:
        errors.append("LLMInsights no contiene evidencia")
    evidence_path = POWERBI / "InsightEvidence.csv"
    if not evidence_path.exists():
        errors.append("InsightEvidence ausente")
    else:
        evidence = pd.read_csv(evidence_path)
        if evidence.empty:
            errors.append("InsightEvidence vacia")
        elif not set(evidence["article_key"].astype(str)).issubset(set(fact["article_key"].astype(str))):
            errors.append("InsightEvidence contiene artículos huérfanos")
        elif evidence.duplicated(["insight_id", "article_key", "pipeline_run_id"]).any():
            errors.append("InsightEvidence contiene vínculos duplicados")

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
