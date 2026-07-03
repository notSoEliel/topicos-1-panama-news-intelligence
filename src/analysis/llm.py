"""Analisis con Groq principal, Ollama fallback opcional y heuristica final."""

from __future__ import annotations

import json
import os
from typing import Any, Callable

import requests
from dotenv import load_dotenv
from groq import Groq

from src.analysis.heuristics import CATEGORIES, heuristic_analyze
from src.normalize import clean_text


load_dotenv()


def analyze_article(article: dict, prefer_groq: bool = True, allow_ollama: bool = True) -> dict:
    fallback = heuristic_analyze(article)
    if prefer_groq and os.getenv("GROQ_API_KEY"):
        try:
            return _merge_analysis(fallback, _groq_analyze(article), f"groq:{os.getenv('GROQ_MODEL', 'llama-3.1-8b-instant')}")
        except Exception as exc:
            fallback["analysis_reason"] += f"; Groq fallo: {exc.__class__.__name__}"
            fallback["analysis_method"] = "heuristic_fallback:groq_failed"
    if allow_ollama:
        try:
            return _merge_analysis(fallback, _ollama_analyze(article), f"ollama:{os.getenv('OLLAMA_MODEL', 'gemma3:4b')}")
        except Exception as exc:
            fallback["analysis_reason"] += f"; Ollama fallo: {exc.__class__.__name__}"
            fallback["analysis_method"] = "heuristic_fallback:llm_unavailable"
    return fallback


def enrich_articles(
    articles: list[dict],
    prefer_groq: bool = True,
    allow_ollama: bool = True,
    progress: Callable[[str], None] | None = None,
) -> list[dict]:
    enriched = []
    total = len(articles)
    for index, article in enumerate(articles, start=1):
        if progress:
            title = clean_text(article.get("title", ""))[:64] or "articulo sin titulo"
            progress(f"Analizando noticia {index}/{total}: {title}")
        analysis = analyze_article(article, prefer_groq=prefer_groq, allow_ollama=allow_ollama)
        topics = analysis.get("topics", [])
        enriched.append({**article, **analysis, "topics_text": ", ".join(topics if isinstance(topics, list) else [str(topics)])})
    return enriched


def _prompt(article: dict) -> str:
    schema = {
        "category": CATEGORIES,
        "sentiment": ["positivo", "neutral", "negativo"],
        "sentiment_score": "number -1 to 1",
        "criticality": ["baja", "media", "alta"],
        "risk_score": "integer 0 to 100",
        "topics": "3 to 5 short Spanish labels",
        "summary": "one Spanish sentence",
        "alert_reason": "short reason if critical",
        "analysis_reason": "short evidence explanation",
    }
    payload = {
        "schema": schema,
        "article": {
            "title": article.get("title", ""),
            "source": article.get("source", ""),
            "section": article.get("category_original", ""),
            "description": article.get("description", ""),
            "text": clean_text(article.get("text", ""))[:3500],
        },
    }
    return json.dumps(payload, ensure_ascii=False)


def _groq_analyze(article: dict) -> dict:
    client = Groq(api_key=os.environ["GROQ_API_KEY"])
    model = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
    response = client.chat.completions.create(
        model=model,
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": "Clasifica noticias panamenas para monitoreo ejecutivo. Responde solo JSON valido."},
            {"role": "user", "content": _prompt(article)},
        ],
    )
    return json.loads(response.choices[0].message.content or "{}")


def _ollama_analyze(article: dict) -> dict:
    host = os.getenv("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
    model = os.getenv("OLLAMA_MODEL", "gemma3:4b")
    response = requests.post(
        f"{host}/api/chat",
        timeout=35,
        json={
            "model": model,
            "stream": False,
            "format": "json",
            "options": {"temperature": 0},
            "messages": [
                {"role": "system", "content": "Clasifica noticias panamenas. Responde solo JSON valido."},
                {"role": "user", "content": _prompt(article)},
            ],
        },
    )
    response.raise_for_status()
    return json.loads(response.json()["message"]["content"])


def _merge_analysis(fallback: dict, parsed: dict[str, Any], method: str) -> dict:
    merged = fallback.copy()
    category = _text(parsed.get("category"), fallback["category"])
    sentiment = _text(parsed.get("sentiment"), fallback["sentiment"]).lower()
    criticality = _text(parsed.get("criticality"), fallback["criticality"]).lower()
    if category not in CATEGORIES:
        category = fallback["category"]
    if sentiment not in {"positivo", "neutral", "negativo"}:
        sentiment = fallback["sentiment"]
    if criticality not in {"baja", "media", "alta"}:
        criticality = fallback["criticality"]
    merged.update(
        {
            "category": category,
            "sentiment": sentiment,
            "sentiment_score": _float(parsed.get("sentiment_score"), fallback["sentiment_score"]),
            "criticality": criticality,
            "risk_score": int(max(0, min(_float(parsed.get("risk_score"), fallback["risk_score"]), 100))),
            "topics": _topics(parsed.get("topics"), fallback["topics"]),
            "summary": _text(parsed.get("summary"), fallback["summary"]),
            "alert_reason": _text(parsed.get("alert_reason"), fallback["alert_reason"]),
            "analysis_reason": _text(parsed.get("analysis_reason"), fallback["analysis_reason"]),
            "analysis_method": method,
        }
    )
    return merged


def _text(value: object, fallback: str) -> str:
    if isinstance(value, list):
        value = value[0] if value else fallback
    if isinstance(value, dict):
        value = fallback
    return clean_text(value) or fallback


def _float(value: object, fallback: float) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return float(fallback)


def _topics(value: object, fallback: list[str]) -> list[str]:
    if isinstance(value, list):
        topics = [clean_text(item) for item in value if clean_text(item)]
    elif isinstance(value, str):
        topics = [clean_text(item) for item in value.split(",") if clean_text(item)]
    else:
        topics = fallback
    return topics[:5] or fallback[:5]
