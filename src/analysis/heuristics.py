"""Fallback local explicable para clasificacion y riesgo."""

from __future__ import annotations

from collections import Counter

from src.normalize import clean_text
from src.analysis.risk import alert_priority, compose_risk, risk_level
from src.analysis.contracts import RISK_CONTRACT_VERSION, RISK_SCORE_SCALE


CATEGORIES = ["Politica", "Economia", "Seguridad", "Salud", "Educacion", "Deportes", "Ambiente", "Internacional", "General"]

CATEGORY_TERMS = {
    "Politica": ["gobierno", "asamblea", "presidente", "ministro", "eleccion", "diputado", "ley", "partido"],
    "Economia": ["economia", "precio", "mercado", "canal", "banco", "empleo", "inversion", "exportacion"],
    "Seguridad": ["homicidio", "asesinato", "robo", "captura", "droga", "violencia", "policia", "delito", "muerto"],
    "Salud": ["salud", "hospital", "paciente", "medico", "vacuna", "enfermedad"],
    "Educacion": ["meduca", "escuela", "universidad", "docente", "estudiante", "clase"],
    "Deportes": ["futbol", "beisbol", "seleccion", "liga", "partido", "deporte"],
    "Ambiente": ["ambiente", "clima", "lluvia", "rio", "contaminacion", "bosque"],
    "Internacional": ["eeuu", "colombia", "china", "peru", "mundo", "internacional", "frontera"],
}

NEGATIVE_TERMS = ["crisis", "homicidio", "asesinato", "muerto", "muerte", "violencia", "corrupcion", "protesta", "denuncia", "bloqueo", "inseguridad"]
POSITIVE_TERMS = ["avance", "acuerdo", "inaugura", "mejora", "crece", "beneficio", "gana", "fortalece"]
CRITICAL_TERMS = ["homicidio", "asesinato", "muerto", "muerte", "corrupcion", "violencia", "crisis", "protesta", "bloqueo", "emergencia", "canal", "inseguridad"]


def plain(text: str) -> str:
    return text.translate(str.maketrans("áéíóúñÁÉÍÓÚÑ", "aeiounAEIOUN")).lower()


def heuristic_analyze(article: dict) -> dict:
    text = plain(clean_text(f"{article.get('title', '')} {article.get('description', '')} {article.get('text', '')} {article.get('category_original', '')}"))
    category_scores = {cat: sum(1 for term in terms if plain(term) in text) for cat, terms in CATEGORY_TERMS.items()}
    category = max(category_scores, key=category_scores.get)
    if category_scores[category] == 0:
        category = article.get("category_original", "General")
        category = category if category in CATEGORIES else "General"

    negative_hits = sorted(term for term in NEGATIVE_TERMS if term in text)
    positive_hits = sorted(term for term in POSITIVE_TERMS if term in text)
    critical_hits = sorted(term for term in CRITICAL_TERMS if term in text)
    sentiment_score = max(min((len(positive_hits) - len(negative_hits)) / 5, 1), -1)
    sentiment = "neutral"
    if sentiment_score <= -0.2:
        sentiment = "negativo"
    elif sentiment_score >= 0.2:
        sentiment = "positivo"
    severity = min(100, 30 + (len(critical_hits) * 15) + (20 if sentiment == "negativo" else 0))
    urgency = min(100, 25 + (len(critical_hits) * 18))
    relevance = 75 if any(token in text for token in ("panama", "colon", "panamena", "panameno")) else 35
    affected_scope = min(100, 25 + (len(critical_hits) * 12))
    risk_score = compose_risk(severity, urgency, relevance, affected_scope)
    priority = alert_priority(risk_score, relevance, severity, urgency)

    words = [word for word in text.split() if len(word) > 5 and word not in {"panama", "noticia", "sobre"}]
    topics = critical_hits or [word for word, _ in Counter(words).most_common(5)]
    reason = []
    if critical_hits:
        reason.append("terminos criticos: " + ", ".join(critical_hits[:3]))
    if negative_hits:
        reason.append("tono negativo: " + ", ".join(negative_hits[:3]))
    return {
        "category": category,
        "sentiment": sentiment,
        "sentiment_score": round(float(sentiment_score), 2),
        "criticality": risk_level(risk_score),
        "risk_score": risk_score,
        "severity_score": severity,
        "urgency_score": urgency,
        "panama_relevance_score": relevance,
        "affected_scope_score": affected_scope,
        "risk_contract_version": RISK_CONTRACT_VERSION,
        "score_scale": RISK_SCORE_SCALE,
        "novelty_score": 50,
        "alert_priority": priority,
        "has_priority_alert": priority in {"P1", "P2"},
        "requires_human_review": priority in {"P1", "P2"},
        "topics": topics[:5],
        "summary": clean_text(article.get("description") or article.get("text") or article.get("title"))[:220],
        "alert_reason": ", ".join(critical_hits[:3]) if critical_hits else "",
        "analysis_reason": "; ".join(reason) or "sin terminos criticos fuertes en heuristica local",
        "analysis_method": "heuristic_fallback",
    }
