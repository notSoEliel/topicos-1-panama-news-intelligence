"""Fallback local explicable para clasificacion y riesgo."""

from __future__ import annotations

from collections import Counter

from src.normalize import clean_text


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
    criticality = "alta" if critical_hits and sentiment == "negativo" else "media" if critical_hits else "baja"
    risk_score = min(100, 20 + (len(critical_hits) * 18) + (len(negative_hits) * 10) + (20 if criticality == "alta" else 0))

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
        "criticality": criticality,
        "risk_score": risk_score,
        "topics": topics[:5],
        "summary": clean_text(article.get("description") or article.get("text") or article.get("title"))[:220],
        "alert_reason": ", ".join(critical_hits[:3]) if critical_hits else "",
        "analysis_reason": "; ".join(reason) or "sin terminos criticos fuertes en heuristica local",
        "analysis_method": "heuristic_fallback",
    }
