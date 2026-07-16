"""Riesgo compuesto y prioridades operativas, calculados fuera del LLM."""

from __future__ import annotations


def compose_risk(
    severity: float,
    urgency: float,
    panama_relevance: float,
    affected_scope: float,
    novelty: float = 50,
) -> int:
    value = (
        (0.35 * _bounded(severity))
        + (0.25 * _bounded(urgency))
        + (0.25 * _bounded(panama_relevance))
        + (0.10 * _bounded(affected_scope))
        + (0.05 * _bounded(novelty))
    )
    return int(round(max(0, min(value, 100))))


def risk_level(score: float) -> str:
    score = _bounded(score)
    if score >= 75:
        return "critico"
    if score >= 50:
        return "alto"
    if score >= 25:
        return "moderado"
    return "bajo"


def alert_priority(score: float, panama_relevance: float, severity: float, urgency: float) -> str:
    score = _bounded(score)
    relevance = _bounded(panama_relevance)
    if (score >= 75 and relevance >= 60) or (severity >= 90 and urgency >= 80 and relevance >= 50):
        return "P1"
    if score >= 60 and relevance >= 40:
        return "P2"
    if score >= 45:
        return "P3"
    return "informativa"


def _bounded(value: object) -> float:
    try:
        return max(0.0, min(float(value), 100.0))
    except (TypeError, ValueError):
        return 0.0
