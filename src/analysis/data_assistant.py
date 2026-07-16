"""Asistente de consultas controladas sobre el dataset analizado."""

from __future__ import annotations

import json
import os
import unicodedata
from dataclasses import dataclass
from typing import Any

import pandas as pd
from groq import Groq

from src.normalize import clean_text


ALLOWED_INTENTS = {"count", "average", "percentage", "top", "compare", "filter", "summarize"}
ALLOWED_DIMENSIONS = {"source", "category", "sentiment", "criticality", "alert_priority", "cluster_label"}
ALLOWED_METRICS = {"articles", "risk_score", "sentiment_score", "word_count", "extraction_completeness"}
ALLOWED_FIELDS = ALLOWED_DIMENSIONS | ALLOWED_METRICS


@dataclass
class AssistantResponse:
    answer: str
    method: str
    plan: dict[str, Any]
    calculation: dict[str, Any]
    evidence: pd.DataFrame
    trace: list[str]


def answer_data_question(
    df: pd.DataFrame,
    question: str,
    *,
    prefer_groq: bool = True,
) -> AssistantResponse:
    trace = []
    question = clean_text(question)
    if df.empty:
        return AssistantResponse(
            answer="No hay datos disponibles para responder la pregunta.",
            method="sin datos",
            plan={},
            calculation={},
            evidence=pd.DataFrame(),
            trace=["Asistente: dataset vacio."],
        )

    plan = None
    method = "heuristica_local"
    if prefer_groq and os.getenv("GROQ_API_KEY"):
        try:
            trace.append("Asistente: Groq genero un plan de consulta estructurado.")
            plan = _groq_plan(df, question)
            _validate_plan(plan, df)
            method = f"groq:{os.getenv('GROQ_MODEL', 'llama-3.1-8b-instant')}"
        except Exception as exc:
            trace.append(f"Asistente: Groq no pudo generar un plan ({exc.__class__.__name__}); se usa heuristica local.")

    if plan is None:
        plan = _heuristic_plan(df, question)
        _validate_plan(plan, df)
        trace.append("Asistente: consulta estructurada local explicable.")

    calculation, evidence = _execute_plan(df, plan)
    if method.startswith("groq"):
        try:
            answer = _groq_answer(question, plan, calculation, evidence)
            trace.append("Asistente: respuesta redactada por Groq a partir del resultado calculado.")
        except Exception as exc:
            trace.append(f"Asistente: Groq no pudo redactar la respuesta ({exc.__class__.__name__}); se usa salida local.")
            answer = _render_local_answer(plan, calculation, evidence)
            method = "heuristica_local:groq_answer_failed"
    else:
        answer = _render_local_answer(plan, calculation, evidence)

    return AssistantResponse(
        answer=answer,
        method=method,
        plan=plan,
        calculation=calculation,
        evidence=evidence,
        trace=trace,
    )


def _groq_plan(df: pd.DataFrame, question: str) -> dict[str, Any]:
    client = Groq(api_key=os.environ["GROQ_API_KEY"])
    context = {
        "sources": sorted(df.get("source", pd.Series(dtype=str)).dropna().astype(str).unique().tolist()),
        "categories": sorted(df.get("category", pd.Series(dtype=str)).dropna().astype(str).unique().tolist()),
        "sentiments": sorted(df.get("sentiment", pd.Series(dtype=str)).dropna().astype(str).unique().tolist()),
        "criticalities": sorted(df.get("criticality", pd.Series(dtype=str)).dropna().astype(str).unique().tolist()),
        "clusters": sorted(df.get("cluster_label", pd.Series(dtype=str)).dropna().astype(str).unique().tolist()),
    }
    schema = {
        "intent": sorted(ALLOWED_INTENTS),
        "metric": sorted(ALLOWED_METRICS),
        "dimension": sorted(ALLOWED_DIMENSIONS) + [None],
        "filters": "list of {field, operator: equals|contains|in, value}",
        "sort": ["asc", "desc"],
        "limit": "integer 1 to 10",
    }
    response = client.chat.completions.create(
        model=os.getenv("GROQ_MODEL", "llama-3.1-8b-instant"),
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "system",
                "content": "Convierte preguntas sobre noticias panamenas en un plan JSON seguro. No inventes campos ni valores.",
            },
            {
                "role": "user",
                "content": json.dumps({"question": question, "allowed_schema": schema, "available_values": context}, ensure_ascii=False),
            },
        ],
    )
    return json.loads(response.choices[0].message.content or "{}")


def _groq_answer(question: str, plan: dict[str, Any], calculation: dict[str, Any], evidence: pd.DataFrame) -> str:
    client = Groq(api_key=os.environ["GROQ_API_KEY"])
    evidence_rows = evidence.head(5).to_dict("records")
    response = client.chat.completions.create(
        model=os.getenv("GROQ_MODEL", "llama-3.1-8b-instant"),
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "system",
                "content": "Responde en espanol sobre datos calculados. No inventes cifras. Devuelve JSON con una sola clave answer.",
            },
            {
                "role": "user",
                "content": json.dumps(
                    {"question": question, "plan": plan, "calculation": calculation, "evidence": evidence_rows},
                    ensure_ascii=False,
                ),
            },
        ],
    )
    parsed = json.loads(response.choices[0].message.content or "{}")
    answer = clean_text(parsed.get("answer", ""))
    if not answer:
        raise ValueError("respuesta vacia")
    return answer


def _heuristic_plan(df: pd.DataFrame, question: str) -> dict[str, Any]:
    text = _plain(question)
    dimension = None
    if any(token in text for token in ("fuente", "medio", "periodico")):
        dimension = "source"
    elif any(token in text for token in ("categoria", "seccion")):
        dimension = "category"
    elif "sentimiento" in text:
        dimension = "sentiment"
    elif any(token in text for token in ("tema", "cluster")):
        dimension = "cluster_label"
    elif "criticidad" in text:
        dimension = "criticality"

    filters = []
    if any(token in text for token in ("critica", "criticas", "critico", "criticos")):
        filters.append({"field": "alert_priority", "operator": "in", "value": ["P1", "P2"]})
    if any(token in text for token in ("negativa", "negativas", "negativo", "negativos")):
        filters.append({"field": "sentiment", "operator": "equals", "value": "negativo"})
    for category in df.get("category", pd.Series(dtype=str)).dropna().astype(str).unique():
        if _plain(category) in text:
            filters.append({"field": "category", "operator": "equals", "value": category})
    for source in df.get("source", pd.Series(dtype=str)).dropna().astype(str).unique():
        if _plain(source) in text:
            filters.append({"field": "source", "operator": "equals", "value": source})

    if dimension == "source" and "riesgo" in text and any(token in text for token in ("mayor", "que fuente", "cual fuente")):
        intent, metric = "top", "risk_score"
    elif any(token in text for token in ("resume", "resumen", "situacion", "situación")):
        intent, metric = "summarize", "risk_score"
    elif any(token in text for token in ("promedio", "media", "riesgo promedio")):
        intent, metric = "average", "risk_score"
    elif any(token in text for token in ("porcentaje", "tasa", "%")):
        intent, metric = "percentage", "articles"
    elif any(token in text for token in ("que fuente", "cual fuente", "mayor riesgo", "mas noticias", "más noticias", "temas mas", "temas más")):
        intent, metric = "top", "risk_score" if "riesgo" in text else "articles"
    elif any(token in text for token in ("critica", "criticas", "critico", "criticos")):
        intent, metric = "count", "articles"
    elif any(token in text for token in ("cuales", "cuáles", "muestra", "lista", "noticias")):
        intent, metric = "filter", "risk_score"
    else:
        intent, metric = "count", "articles"

    return {"intent": intent, "metric": metric, "dimension": dimension, "filters": filters, "sort": "desc", "limit": 5}


def _validate_plan(plan: dict[str, Any], df: pd.DataFrame) -> None:
    if not isinstance(plan, dict) or plan.get("intent") not in ALLOWED_INTENTS:
        raise ValueError("intencion no permitida")
    if plan.get("metric") not in ALLOWED_METRICS:
        raise ValueError("metrica no permitida")
    if plan.get("dimension") not in ALLOWED_DIMENSIONS | {None}:
        raise ValueError("dimension no permitida")
    if plan.get("sort", "desc") not in {"asc", "desc"}:
        raise ValueError("orden no permitido")
    try:
        plan["limit"] = max(1, min(int(plan.get("limit", 5)), 10))
    except (TypeError, ValueError) as exc:
        raise ValueError("limite invalido") from exc
    filters = plan.get("filters", [])
    if not isinstance(filters, list):
        raise ValueError("filtros invalidos")
    for item in filters:
        if not isinstance(item, dict) or item.get("field") not in ALLOWED_FIELDS:
            raise ValueError("campo de filtro no permitido")
        if item.get("operator") not in {"equals", "contains", "in"}:
            raise ValueError("operador no permitido")
        if item.get("operator") == "in" and not isinstance(item.get("value"), list):
            raise ValueError("valor de pertenencia invalido")


def _execute_plan(df: pd.DataFrame, plan: dict[str, Any]) -> tuple[dict[str, Any], pd.DataFrame]:
    work = df.copy()
    for item in plan.get("filters", []):
        field = item["field"]
        if field not in work.columns:
            continue
        values = work[field].fillna("").astype(str)
        target = item.get("value", "")
        if field in {"sentiment", "criticality", "alert_priority"}:
            values = values.str.lower()
            target = [str(value).lower() for value in target] if isinstance(target, list) else str(target).lower()
        if item["operator"] == "equals":
            mask = values.eq(target)
        elif item["operator"] == "in":
            mask = values.isin(target)
        else:
            mask = values.str.contains(str(target), case=False, regex=False)
        work = work[mask]

    limit = plan["limit"]
    metric = plan["metric"]
    metric_column = {"articles": "article_count", "risk_score": "risk_score", "sentiment_score": "sentiment_score", "word_count": "word_count", "extraction_completeness": "extraction_completeness"}[metric]
    if metric_column not in work:
        work[metric_column] = 0

    dimension = plan.get("dimension")
    if plan["intent"] == "count":
        calculation = {"kind": "count", "value": int(len(work)), "metric": metric}
    elif plan["intent"] == "average" and dimension and dimension in work.columns:
        grouped = work.groupby(dimension, dropna=False)[metric_column].mean().reset_index(name="value")
        grouped = grouped.sort_values("value", ascending=plan["sort"] == "asc").head(limit)
        calculation = {"kind": "ranking", "dimension": dimension, "metric": metric, "rows": grouped.to_dict("records")}
        work = work[work[dimension].isin(grouped[dimension].tolist())]
    elif plan["intent"] == "average":
        calculation = {"kind": "average", "value": round(float(work[metric_column].mean()), 2) if len(work) else 0, "metric": metric}
    elif plan["intent"] == "percentage":
        calculation = {"kind": "percentage", "value": round(float(len(work) / max(len(df), 1) * 100), 2), "metric": metric}
    elif dimension and dimension in work.columns:
        grouped = work.groupby(dimension, dropna=False)[metric_column].agg("count" if metric == "articles" else "mean").reset_index(name="value")
        grouped = grouped.sort_values("value", ascending=plan["sort"] == "asc").head(limit)
        calculation = {"kind": "ranking", "dimension": dimension, "metric": metric, "rows": grouped.to_dict("records")}
        work = work[work[dimension].isin(grouped[dimension].tolist())]
    else:
        calculation = {"kind": "count", "value": int(len(work)), "metric": metric}

    evidence = _evidence(work, limit)
    if plan["intent"] == "summarize":
        calculation = {"kind": "summary", "value": int(len(work)), "metric": metric}
    return calculation, evidence


def _evidence(df: pd.DataFrame, limit: int) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=["title", "source", "category", "risk_score", "url"])
    evidence = df.sort_values("risk_score", ascending=False).head(limit).copy()
    columns = [column for column in ["title", "source", "category", "sentiment", "criticality", "risk_score", "summary", "url"] if column in evidence]
    return evidence[columns]


def _render_local_answer(plan: dict[str, Any], calculation: dict[str, Any], evidence: pd.DataFrame) -> str:
    kind = calculation.get("kind")
    if kind == "count":
        return f"El resultado es de {calculation.get('value', 0)} noticias."
    if kind == "average":
        return f"El promedio de {calculation.get('metric')} es {calculation.get('value', 0)}."
    if kind == "percentage":
        return f"La proporción calculada es {calculation.get('value', 0)}%."
    if kind == "ranking":
        rows = calculation.get("rows", [])
        values = "; ".join(f"{row.get(calculation.get('dimension'))}: {round(float(row.get('value', 0)), 2)}" for row in rows)
        return f"Ranking por {calculation.get('dimension')}: {values or 'sin resultados'}."
    if kind == "summary":
        titles = "; ".join(clean_text(value)[:90] for value in evidence.get("title", pd.Series(dtype=str)).head(3))
        return f"Hay {calculation.get('value', 0)} noticias. Las de mayor riesgo incluyen: {titles or 'sin titulares disponibles'}."
    return f"Hay {calculation.get('value', 0)} noticias para revisar."


def _plain(value: object) -> str:
    normalized = unicodedata.normalize("NFD", str(value or ""))
    return "".join(char for char in normalized if unicodedata.category(char) != "Mn").lower()
