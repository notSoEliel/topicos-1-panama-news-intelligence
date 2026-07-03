"""Alertas y resumen ejecutivo."""

from __future__ import annotations

import pandas as pd


def build_alerts(df: pd.DataFrame) -> list[dict]:
    if df.empty:
        return []
    ranked = df.sort_values(["risk_score", "semantic_score"], ascending=False)
    alerts = []
    for _, row in ranked.head(8).iterrows():
        if row.get("criticality") == "alta" or row.get("risk_score", 0) >= 65:
            alerts.append(
                {
                    "title": row.get("title", "Noticia critica"),
                    "source": row.get("source", ""),
                    "category": row.get("category", ""),
                    "risk_score": row.get("risk_score", 0),
                    "reason": row.get("alert_reason") or row.get("analysis_reason", ""),
                    "url": row.get("url", ""),
                }
            )
    return alerts


def source_status(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=["source", "noticias", "riesgo_promedio", "alertas"])
    return (
        df.assign(alerta=df["criticality"].eq("alta"))
        .groupby("source", dropna=False)
        .agg(noticias=("title", "count"), riesgo_promedio=("risk_score", "mean"), alertas=("alerta", "sum"))
        .reset_index()
    )
