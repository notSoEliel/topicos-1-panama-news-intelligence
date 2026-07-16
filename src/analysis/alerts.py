"""Alertas y resumen ejecutivo."""

from __future__ import annotations

import pandas as pd


def build_alerts(df: pd.DataFrame) -> list[dict]:
    if df.empty:
        return []
    ranked = df.sort_values(["risk_score", "semantic_score"], ascending=False)
    alerts = []
    for _, row in ranked.head(8).iterrows():
        if row.get("alert_priority") in {"P1", "P2"}:
            alerts.append(
                {
                    "title": row.get("title", "Noticia critica"),
                    "source": row.get("source", ""),
                    "category": row.get("category", ""),
                    "risk_score": row.get("risk_score", 0),
                    "alert_priority": row.get("alert_priority", "informativa"),
                    "requires_human_review": bool(row.get("requires_human_review", False)),
                    "reason": row.get("alert_reason") or row.get("analysis_reason", ""),
                    "url": row.get("url", ""),
                }
            )
    return alerts


def source_status(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=["source", "noticias", "riesgo_promedio", "alertas", "completitud_extraccion"])
    source_frame = df.copy()
    source_frame["alerta"] = source_frame.get("alert_priority", pd.Series(index=source_frame.index, dtype=str)).isin({"P1", "P2"})
    source_frame["completitud_extraccion"] = source_frame.apply(
        lambda row: round(
            sum(_has_value(row.get(field, "")) for field in ("title", "published_at", "canonical_url", "description", "text"))
            / 5
            * 100,
            1,
        ),
        axis=1,
    )
    return (
        source_frame
        .groupby("source", dropna=False)
        .agg(
            noticias=("title", "count"),
            riesgo_promedio=("risk_score", "mean"),
            alertas=("alerta", "sum"),
            completitud_extraccion=("completitud_extraccion", "mean"),
        )
        .reset_index()
    )


def _has_value(value: object) -> bool:
    return pd.notna(value) and bool(str(value).strip()) and str(value).strip().lower() != "nan"
