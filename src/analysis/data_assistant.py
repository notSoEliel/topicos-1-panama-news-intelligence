"""Asistente de consultas controladas sobre el dataset analizado."""

from __future__ import annotations

import json
import os
import re
import unicodedata
from dataclasses import dataclass
from typing import Any

import pandas as pd
from groq import Groq
import requests
from dotenv import load_dotenv

from src.normalize import clean_text


load_dotenv()

ALLOWED_INTENTS = {"count", "average", "percentage", "top", "compare", "filter", "summarize", "search"}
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
    allow_ollama: bool = True,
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
            plan = _sanitize_llm_plan(plan, question)
            _validate_plan(plan, df)
            method = f"groq:{os.getenv('GROQ_MODEL', 'llama-3.1-8b-instant')}"
        except Exception as exc:
            trace.append(f"Asistente: Groq devolvio un plan incompatible ({exc.__class__.__name__}); se usa heuristica local.")
            plan = None

    if plan is None and allow_ollama:
        try:
            plan = _ollama_plan(df, question)
            plan = _sanitize_llm_plan(plan, question)
            _validate_plan(plan, df)
            method = f"ollama:{os.getenv('OLLAMA_MODEL', 'gemma3:4b')}"
            trace.append("Asistente: Ollama genero un plan de consulta estructurado.")
        except Exception as exc:
            trace.append(f"Asistente: Ollama devolvio un plan incompatible ({exc.__class__.__name__}); se usa heuristica local.")
            plan = None

    if plan is None:
        plan = _heuristic_plan(df, question)
        _validate_plan(plan, df)
        trace.append("Asistente: consulta estructurada local explicable.")

    calculation, evidence = _execute_plan(df, plan)
    answer = None
    if plan.get("intent") == "search":
        answer = _render_grounded_search_answer(calculation, evidence)
        method = f"{method}:respuesta_grounded_local"
        trace.append("Asistente: búsqueda por entidad respondida con evidencia literal para evitar inferencias no demostradas.")
    elif method.startswith("groq"):
        try:
            answer = _groq_answer(question, plan, calculation, evidence)
            trace.append("Asistente: respuesta redactada por Groq a partir del resultado calculado.")
        except Exception as exc:
            trace.append(f"Asistente: Groq no pudo redactar la respuesta ({exc.__class__.__name__}); se usa salida local.")
            method = "heuristica_local:groq_answer_failed"

    if answer is None and allow_ollama:
        try:
            answer = _ollama_answer(question, plan, calculation, evidence)
            trace.append("Asistente: respuesta redactada por Ollama a partir del resultado calculado.")
            method = f"ollama:{os.getenv('OLLAMA_MODEL', 'gemma3:4b')}"
        except Exception as exc:
            trace.append(f"Asistente: Ollama no pudo redactar la respuesta ({exc.__class__.__name__}); se usa salida local.")

    if answer is None:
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
    response = client.chat.completions.create(
        model=os.getenv("GROQ_MODEL", "llama-3.1-8b-instant"),
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "system",
                "content": "Convierte preguntas sobre noticias panameñas en un plan JSON seguro. No inventes campos ni valores. Si preguntan por una persona, lugar, evento o hecho concreto, usa intent search y query_terms con las palabras relevantes.",
            },
            {
                "role": "user",
                "content": json.dumps({"question": question, "allowed_schema": _plan_schema(), "available_values": _plan_context(df)}, ensure_ascii=False),
            },
        ],
    )
    return json.loads(response.choices[0].message.content or "{}")


def _ollama_plan(df: pd.DataFrame, question: str) -> dict[str, Any]:
    host = os.getenv("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
    response = requests.post(
        f"{host}/api/chat",
        timeout=35,
        json={
            "model": os.getenv("OLLAMA_MODEL", "gemma3:4b"),
            "stream": False,
            "format": "json",
            "options": {"temperature": 0},
            "messages": [
                {
                    "role": "system",
                    "content": "Convierte preguntas sobre noticias panameñas en un plan JSON seguro. No inventes campos ni valores. Si preguntan por una persona, lugar, evento o hecho concreto, usa intent search y query_terms con las palabras relevantes.",
                },
                {
                    "role": "user",
                    "content": json.dumps({"question": question, "allowed_schema": _plan_schema(), "available_values": _plan_context(df)}, ensure_ascii=False),
                },
            ],
        },
    )
    response.raise_for_status()
    return json.loads(response.json()["message"]["content"])


def _plan_context(df: pd.DataFrame) -> dict[str, list[str]]:
    return {
        "sources": sorted(df.get("source", pd.Series(dtype=str)).dropna().astype(str).unique().tolist()),
        "categories": sorted(df.get("category", pd.Series(dtype=str)).dropna().astype(str).unique().tolist()),
        "sentiments": sorted(df.get("sentiment", pd.Series(dtype=str)).dropna().astype(str).unique().tolist()),
        "criticalities": sorted(df.get("criticality", pd.Series(dtype=str)).dropna().astype(str).unique().tolist()),
        "clusters": sorted(df.get("cluster_label", pd.Series(dtype=str)).dropna().astype(str).unique().tolist()),
    }


def _plan_schema() -> dict[str, Any]:
    return {
        "intent": sorted(ALLOWED_INTENTS),
        "metric": sorted(ALLOWED_METRICS),
        "dimension": sorted(ALLOWED_DIMENSIONS) + [None],
        "filters": "list of {field, operator: equals|contains|in, value}",
        "query_terms": "list of 1 to 8 relevant words for intent search",
        "sort": ["asc", "desc"],
        "limit": "integer 1 to 10",
    }


def _sanitize_llm_plan(plan: dict[str, Any], question: str) -> dict[str, Any]:
    """Reduce la salida del LLM a un plan compatible y trazable."""
    if not isinstance(plan, dict):
        raise ValueError("plan no es un objeto JSON")
    if plan.get("intent") == "search":
        plan["metric"] = "articles"
        plan["dimension"] = None
        plan["filters"] = []
        question_text = _plain(question)
        terms = [
            clean_text(term).strip()
            for term in plan.get("query_terms", [])
            if isinstance(term, str) and _plain(term).strip() in question_text
        ]
        plan["query_terms"] = terms or _extract_query_terms(question)
    return plan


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


def _ollama_answer(question: str, plan: dict[str, Any], calculation: dict[str, Any], evidence: pd.DataFrame) -> str:
    host = os.getenv("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
    response = requests.post(
        f"{host}/api/chat",
        timeout=60,
        json={
            "model": os.getenv("OLLAMA_MODEL", "gemma3:4b"),
            "stream": False,
            "format": "json",
            "options": {"temperature": 0},
            "messages": [
                {
                    "role": "system",
                    "content": "Responde en español sobre datos calculados de noticias. No inventes cifras ni hechos. Usa exclusivamente la evidencia entregada y devuelve JSON con una sola clave answer.",
                },
                {
                    "role": "user",
                    "content": json.dumps(
                        {"question": question, "plan": plan, "calculation": calculation, "evidence": evidence.head(5).to_dict("records")},
                        ensure_ascii=False,
                    ),
                },
            ],
        },
    )
    response.raise_for_status()
    answer = clean_text(json.loads(response.json()["message"]["content"]).get("answer", ""))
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

    query_terms = []
    if dimension == "source" and "riesgo" in text and any(token in text for token in ("mayor", "que fuente", "cual fuente")):
        intent, metric = "top", "risk_score"
    elif "tema" in text and any(token in text for token in ("emerge", "aparece", "predomina", "dominante")):
        intent, metric, dimension = "top", "articles", "cluster_label"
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
        intent, metric = "search", "articles"
        query_terms = _extract_query_terms(question)

    return {"intent": intent, "metric": metric, "dimension": dimension, "filters": filters, "query_terms": query_terms, "sort": "desc", "limit": 5}


def _validate_plan(plan: dict[str, Any], df: pd.DataFrame) -> None:
    if not isinstance(plan, dict) or not isinstance(plan.get("intent"), str) or plan.get("intent") not in ALLOWED_INTENTS:
        raise ValueError("intencion no permitida")
    if not isinstance(plan.get("metric"), str) or plan.get("metric") not in ALLOWED_METRICS:
        raise ValueError("metrica no permitida")
    dimension = plan.get("dimension")
    if dimension is not None and (not isinstance(dimension, str) or dimension not in ALLOWED_DIMENSIONS):
        raise ValueError("dimension no permitida")
    if not isinstance(plan.get("sort", "desc"), str) or plan.get("sort", "desc") not in {"asc", "desc"}:
        raise ValueError("orden no permitido")
    try:
        plan["limit"] = max(1, min(int(plan.get("limit", 5)), 10))
    except (TypeError, ValueError) as exc:
        raise ValueError("limite invalido") from exc
    filters = plan.get("filters", [])
    if not isinstance(filters, list):
        raise ValueError("filtros invalidos")
    for item in filters:
        if not isinstance(item, dict) or not isinstance(item.get("field"), str) or item.get("field") not in ALLOWED_FIELDS:
            raise ValueError("campo de filtro no permitido")
        if not isinstance(item.get("operator"), str) or item.get("operator") not in {"equals", "contains", "in"}:
            raise ValueError("operador no permitido")
        if item.get("operator") == "in" and not isinstance(item.get("value"), list):
            raise ValueError("valor de pertenencia invalido")
    plan["filters"] = filters
    query_terms = plan.get("query_terms", [])
    if not isinstance(query_terms, list) or len(query_terms) > 8 or any(not isinstance(term, str) or not term.strip() for term in query_terms):
        raise ValueError("terminos de busqueda invalidos")
    plan["query_terms"] = [clean_text(term).strip() for term in query_terms[:8]]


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

    query_terms = [term for term in plan.get("query_terms", []) if term]
    if plan["intent"] == "search":
        search_columns = [column for column in ["title", "description", "summary", "text", "topics_text", "author", "source", "category"] if column in work]
        scores = pd.Series(0, index=work.index, dtype="int64")
        for term in query_terms:
            term_score = pd.Series(False, index=work.index)
            for column in search_columns:
                term_score = term_score | work[column].fillna("").astype(str).map(_plain).str.contains(_plain(term), regex=False)
            scores = scores.add(term_score.astype("int64"), fill_value=0)
        required_matches = len(query_terms)
        work = work.loc[scores.eq(required_matches) if required_matches else scores.gt(0)].copy()
        work["_query_match_score"] = scores.loc[work.index].astype(int)

    limit = plan["limit"]
    metric = plan["metric"]
    metric_column = {"articles": "article_count", "risk_score": "risk_score", "sentiment_score": "sentiment_score", "word_count": "word_count", "extraction_completeness": "extraction_completeness"}[metric]
    if metric_column not in work:
        work[metric_column] = 0

    dimension = plan.get("dimension")
    if plan["intent"] == "search":
        calculation = {"kind": "search", "value": int(len(work)), "metric": metric, "query_terms": query_terms}
    elif plan["intent"] == "count":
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

    evidence = _evidence(work, limit, sort_column="_query_match_score" if plan["intent"] == "search" else None)
    if plan["intent"] == "summarize":
        calculation = {"kind": "summary", "value": int(len(work)), "metric": metric}
    return calculation, evidence


def _evidence(df: pd.DataFrame, limit: int, sort_column: str | None = None) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=["title", "source", "category", "risk_score", "url"])
    order_column = sort_column if sort_column in df.columns else "risk_score"
    evidence = df.sort_values(order_column, ascending=False).head(limit).copy()
    columns = [column for column in ["title", "source", "category", "sentiment", "criticality", "risk_score", "summary", "url"] if column in evidence]
    return evidence[columns]


def _render_local_answer(plan: dict[str, Any], calculation: dict[str, Any], evidence: pd.DataFrame) -> str:
    kind = calculation.get("kind")
    if kind == "search":
        return _render_grounded_search_answer(calculation, evidence)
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


def _render_grounded_search_answer(calculation: dict[str, Any], evidence: pd.DataFrame) -> str:
    terms = ", ".join(calculation.get("query_terms", [])) or "la consulta"
    if not calculation.get("value"):
        return f"No encontré noticias que mencionen {terms} en este snapshot."
    excerpts = []
    for _, row in evidence.head(3).iterrows():
        source = clean_text(row.get("source", "Fuente no identificada"))
        title = clean_text(row.get("title", "Titular no disponible"))
        summary = clean_text(row.get("summary", ""))
        excerpts.append(f"{source}: {title}. {summary[:260]}".strip(". "))
    evidence_text = " | ".join(excerpts)
    return (
        f"Encontré {calculation.get('value', 0)} noticia(s) donde aparece {terms}. "
        "Esto confirma una mención, pero no demuestra por sí solo que esa entidad sea el protagonista o el resultado principal. "
        f"Evidencia literal: {evidence_text or 'sin extracto disponible'}."
    )


def _plain(value: object) -> str:
    normalized = unicodedata.normalize("NFD", str(value or ""))
    return "".join(char for char in normalized if unicodedata.category(char) != "Mn").lower()


def _extract_query_terms(question: str) -> list[str]:
    stopwords = {
        "que", "como", "cuando", "donde", "quien", "por", "para", "con", "sin", "del", "las", "los", "una", "uno", "unos", "unas", "un", "el", "la", "lo", "se", "le", "les", "en", "a", "de", "y", "o", "es", "fue", "paso", "pasar", "sucedio", "ocurrio", "dijo", "hay", "noticia", "noticias"
    }
    normalized_stopwords = {_plain(value) for value in stopwords}
    terms = []
    for token in re.findall(r"[\wáéíóúüñ]{3,}", str(question), flags=re.IGNORECASE):
        normalized = _plain(token)
        if normalized not in normalized_stopwords and normalized not in {_plain(value) for value in terms}:
            terms.append(token)
    return terms[:8]
