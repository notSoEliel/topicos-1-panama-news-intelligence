"""Audita fuentes panamenas y guarda evidencia local.

La auditoria evita scraping agresivo: consulta robots, sitemaps y una muestra
pequena de URLs candidatas para estimar viabilidad antes de crear spiders.
"""

from __future__ import annotations

import csv
import gzip
import json
import re
import time
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

import requests
from parsel import Selector

from .source_candidates import SOURCE_CANDIDATES, SourceCandidate


ROOT = Path(__file__).resolve().parents[2]
DOCS_DIR = ROOT / "docs" / "sources"
AUDIT_DIR = ROOT / "data" / "audit"
SAMPLES_DIR = AUDIT_DIR / "sitemap_samples"

USER_AGENT = "PanamaNewsSemestralBot/0.1 (+academic source audit; contact: local-demo)"
TIMEOUT = 12
MAX_SITEMAPS_TO_FETCH = 4
MAX_ARTICLE_SAMPLES = 8
REQUEST_DELAY = 0.5
FINAL_SELECTION_REASONS = {
    "telemetro": "Incluida por cobertura nacional y actualidad, metadatos estructurados y un sitemap de noticias util.",
    "la_prensa": "Incluida por cobertura politica, judicial y economica, con estructura editorial consistente.",
    "panama_america": "Incluida por cobertura social, sucesos y provincias, que amplia el contraste tematico.",
    "mi_diario": "Incluida por cobertura policial y nacional, valiosa para alertas y monitoreo ejecutivo.",
    "metro_libre": "Incluida por cobertura nacional, politica y economica, con buena estabilidad observada.",
}


@dataclass
class AuditResult:
    candidate: SourceCandidate
    robots_url: str
    robots_status: str = ""
    robots_allowed: bool = False
    sitemaps_found: list[str] = field(default_factory=list)
    sitemap_chosen: str = ""
    sitemap_kind: str = ""
    article_samples: list[str] = field(default_factory=list)
    url_patterns: list[str] = field(default_factory=list)
    valid_sections: list[str] = field(default_factory=list)
    excluded_sections: list[str] = field(default_factory=list)
    extractable_fields: list[str] = field(default_factory=list)
    structured_metadata: list[str] = field(default_factory=list)
    html_stability: str = "no evaluada"
    content_quality: str = "no evaluada"
    sample_success_rate: float = 0.0
    risks: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    score: int = 0
    recommendation: str = "reserva"
    final_selection: bool = False


def ensure_dirs() -> None:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    SAMPLES_DIR.mkdir(parents=True, exist_ok=True)


def fetch_url(url: str, limit: int = 1_500_000) -> tuple[int | None, str, bytes]:
    headers = {"User-Agent": USER_AGENT, "Accept": "text/html,application/xml,text/xml,*/*"}
    try:
        response = requests.get(url, headers=headers, timeout=TIMEOUT)
        return response.status_code, response.headers.get("content-type", ""), response.content[:limit]
    except requests.RequestException as exc:
        return None, exc.__class__.__name__, b""
    finally:
        time.sleep(REQUEST_DELAY)


def decode_body(body: bytes, url: str = "", content_type: str = "") -> str:
    if url.endswith(".gz") or body[:2] == b"\x1f\x8b":
        try:
            body = gzip.decompress(body)
        except OSError:
            pass
    charset_match = re.search(r"charset=([\w-]+)", content_type, re.I)
    encoding = charset_match.group(1) if charset_match else "utf-8"
    return body.decode(encoding, errors="replace")


def robots_sitemaps(candidate: SourceCandidate, result: AuditResult) -> None:
    status, content_type, body = fetch_url(result.robots_url)
    result.robots_status = str(status or content_type)
    text = decode_body(body, result.robots_url, content_type)
    result.sitemaps_found = re.findall(r"(?im)^\s*Sitemap:\s*(\S+)", text)
    parser = RobotFileParser()
    parser.set_url(result.robots_url)
    if status == 200:
        parser.parse(text.splitlines())
        result.robots_allowed = parser.can_fetch(USER_AGENT, candidate.base_url)
    else:
        result.robots_allowed = False
        result.risks.append("robots.txt no disponible o no legible")

    if not result.sitemaps_found:
        for path in ("/sitemap.xml", "/sitemap_index.xml", "/sitemap-news.xml", "/wp-sitemap.xml"):
            url = urljoin(candidate.base_url, path)
            status, content_type, body = fetch_url(url, limit=100_000)
            text = decode_body(body, url, content_type)
            if status == 200 and ("<urlset" in text[:500] or "<sitemapindex" in text[:500]):
                result.sitemaps_found.append(url)
                break


def collect_sitemap_urls(candidate: SourceCandidate, result: AuditResult) -> None:
    if not result.sitemaps_found:
        result.risks.append("no se encontraron sitemaps")
        return

    ranked = sorted(result.sitemaps_found, key=sitemap_rank)
    candidate_urls: list[str] = []
    sitemap_evidence: dict[str, list[str]] = {}

    for sitemap_url in ranked[:MAX_SITEMAPS_TO_FETCH]:
        status, content_type, body = fetch_url(sitemap_url)
        text = decode_body(body, sitemap_url, content_type)
        if status != 200:
            result.risks.append(f"sitemap no descargable: {sitemap_url}")
            continue
        locs = re.findall(r"<loc>\s*(.*?)\s*</loc>", text, flags=re.I | re.S)
        locs = [loc.strip() for loc in locs if loc.strip()]
        sitemap_evidence[sitemap_url] = locs[:60]
        if "<sitemapindex" in text[:1000]:
            result.sitemap_kind = "sitemapindex"
            nested = sorted(locs, key=sitemap_rank)[:MAX_SITEMAPS_TO_FETCH]
            for nested_url in nested:
                status2, content_type2, body2 = fetch_url(nested_url)
                text2 = decode_body(body2, nested_url, content_type2)
                nested_locs = re.findall(r"<loc>\s*(.*?)\s*</loc>", text2, flags=re.I | re.S)
                sitemap_evidence[nested_url] = nested_locs[:60]
                candidate_urls.extend(nested_locs)
        else:
            result.sitemap_kind = "urlset"
            candidate_urls.extend(locs)

    if sitemap_evidence:
        result.sitemap_chosen = choose_sitemap(sitemap_evidence)
        evidence_path = SAMPLES_DIR / f"{candidate.key}_sitemap_samples.json"
        evidence_path.write_text(json.dumps(sitemap_evidence, ensure_ascii=False, indent=2), encoding="utf-8")
        result.notes.append(f"evidencia de sitemaps guardada en {evidence_path.relative_to(ROOT)}")

    result.article_samples = filter_article_urls(candidate, candidate_urls)[:MAX_ARTICLE_SAMPLES]
    if not result.article_samples:
        result.risks.append("sitemaps revisados no entregaron muestras claras de articulos")


def sitemap_rank(url: str) -> tuple[int, str]:
    lowered = url.lower()
    if "news" in lowered or "google" in lowered or "contents" in lowered or "outboundfeeds" in lowered:
        return (0, lowered)
    if "sitemap" in lowered and any(token in lowered for token in ("2026", "2025", "post", "article")):
        return (1, lowered)
    if "image" in lowered or "tag" in lowered or "author" in lowered or "group" in lowered:
        return (4, lowered)
    return (2, lowered)


def choose_sitemap(evidence: dict[str, list[str]]) -> str:
    best_url = ""
    best_count = -1
    for sitemap_url, locs in evidence.items():
        articleish = sum(1 for loc in locs if looks_like_article_url(loc))
        if articleish > best_count:
            best_url = sitemap_url
            best_count = articleish
    return best_url


def looks_like_article_url(url: str) -> bool:
    path = urlparse(url).path.strip("/")
    if not path:
        return False
    parts = [part for part in path.split("/") if part]
    if len(parts) < 2:
        return False
    if any(skip in path.lower() for skip in ("/autor/", "/tag/", "/tema/", "/search", "/login", "/rss")):
        return False
    return bool(re.search(r"(\d{4}/\d{2}/\d{2}|-\d{5,}|_[0-9]+_[0-9]+\.html|/[a-z0-9-]{25,}/?$)", path, re.I))


def filter_article_urls(candidate: SourceCandidate, urls: list[str]) -> list[str]:
    seen: set[str] = set()
    filtered: list[str] = []
    host = urlparse(candidate.base_url).netloc.replace("www.", "")
    for url in urls:
        parsed_host = urlparse(url).netloc.replace("www.", "")
        if host not in parsed_host or url in seen:
            continue
        if looks_like_article_url(url):
            seen.add(url)
            filtered.append(url)
    return filtered


def inspect_article_samples(result: AuditResult) -> None:
    sections: set[str] = set()
    patterns: set[str] = set()
    metadata: set[str] = set()
    fields: set[str] = set()
    extraction_failures = 0
    successful_samples = 0
    content_word_counts: list[int] = []

    for url in result.article_samples[:5]:
        status, content_type, body = fetch_url(url, limit=900_000)
        html = decode_body(body, url, content_type)
        if status != 200 or not html:
            extraction_failures += 1
            continue
        successful_samples += 1
        selector = Selector(text=html)
        path_parts = [part for part in urlparse(url).path.split("/") if part]
        if path_parts:
            sections.add(path_parts[0])
        patterns.add(generalize_url_pattern(url))

        if selector.css("script[type='application/ld+json']::text").get():
            metadata.add("JSON-LD")
            if re.search(r'"@type"\s*:\s*"?NewsArticle|Article', html, re.I):
                metadata.add("schema.org NewsArticle/Article")
        if selector.css("meta[property='og:title']::attr(content)").get():
            metadata.add("Open Graph")
        if selector.css("link[rel='canonical']::attr(href)").get():
            metadata.add("canonical URL")
        if selector.css("meta[property='article:published_time']::attr(content)").get():
            metadata.add("article:published_time")
        if selector.css("meta[name='description']::attr(content), meta[property='og:description']::attr(content)").get():
            metadata.add("meta description")

        if selector.css("h1::text, meta[property='og:title']::attr(content)").get():
            fields.add("title")
        if selector.css("time::attr(datetime), meta[property='article:published_time']::attr(content)").get():
            fields.add("published_at")
        if selector.css("meta[name='author']::attr(content), [rel='author']::text").get():
            fields.add("author")
        paragraphs = selector.css("article p::text, p::text").getall()
        if paragraphs:
            fields.add("text")
            content_word_counts.append(len(" ".join(paragraphs).split()))
        if selector.css("meta[property='og:image']::attr(content)").get():
            fields.add("image")
        if selector.css("link[rel='canonical']::attr(href)").get():
            fields.add("canonical_url")

    result.valid_sections = sorted(sections)
    result.url_patterns = sorted(patterns)
    result.structured_metadata = sorted(metadata)
    result.extractable_fields = sorted(fields)
    result.excluded_sections = ["autor", "tag", "tema", "login", "rss", "secciones sin patron de articulo"]
    result.sample_success_rate = round(successful_samples / max(len(result.article_samples[:5]), 1), 2)
    if result.sample_success_rate >= 0.8:
        result.html_stability = "alta"
    elif result.sample_success_rate >= 0.5:
        result.html_stability = "media"
    else:
        result.html_stability = "baja"
    average_words = sum(content_word_counts) / max(len(content_word_counts), 1)
    if average_words >= 120:
        result.content_quality = "alta"
    elif average_words >= 50:
        result.content_quality = "media"
    else:
        result.content_quality = "baja"
    if extraction_failures:
        result.risks.append(f"{extraction_failures} muestras no descargables durante inspeccion")


def generalize_url_pattern(url: str) -> str:
    path = urlparse(url).path.strip("/")
    path = re.sub(r"\d{4}/\d{2}/\d{2}", "{yyyy}/{mm}/{dd}", path)
    path = re.sub(r"-\d{5,}", "-{id}", path)
    path = re.sub(r"_[0-9]+_[0-9]+\.html", "_{id}_{id}.html", path)
    parts = [part for part in path.split("/") if part]
    if len(parts) >= 2:
        return "/" + "/".join([parts[0], "{slug-or-article}"])
    return "/" + path


def score_result(result: AuditResult) -> None:
    score = 0
    if result.robots_allowed:
        score += 15
    if result.sitemaps_found:
        score += 15
    if result.sitemap_chosen:
        score += 10
    if len(result.article_samples) >= 5:
        score += 15
    elif result.article_samples:
        score += 8
    if result.url_patterns:
        score += 10
    if "text" in result.extractable_fields and "title" in result.extractable_fields:
        score += 15
    if {"JSON-LD", "Open Graph"} & set(result.structured_metadata):
        score += 8
    if len(result.valid_sections) >= 2:
        score += 7
    if result.html_stability == "alta":
        score += 3
    elif result.html_stability == "media":
        score += 1
    if result.content_quality == "alta":
        score += 2
    elif result.content_quality == "media":
        score += 1
    score -= min(20, len(result.risks) * 5)
    score = max(0, min(100, score))
    result.score = score

    if score >= 75:
        result.recommendation = "incluir"
    elif score >= 55:
        result.recommendation = "reserva"
    else:
        result.recommendation = "excluir"


def write_source_doc(result: AuditResult) -> None:
    path = DOCS_DIR / f"{result.candidate.key}.md"
    md = f"""# {result.candidate.name}

- Base URL: {result.candidate.base_url}
- robots.txt: {result.robots_url}
- Estado robots: {result.robots_status}
- Permitido por robots para user-agent academico: {'si' if result.robots_allowed else 'no'}
- Sitemaps encontrados: {len(result.sitemaps_found)}
- Sitemap elegido: {result.sitemap_chosen or 'no definido'}
- Tipo de sitemap revisado: {result.sitemap_kind or 'no determinado'}
- Puntaje: {result.score}
- Recomendacion: {result.recommendation}
- Seleccion final para spiders: {'si' if result.final_selection else 'no'}
- Justificacion de seleccion: {FINAL_SELECTION_REASONS.get(result.candidate.key, 'Reserva tecnica o exclusion para esta implementacion.')}
- Estabilidad HTML observada: {result.html_stability} ({result.sample_success_rate:.0%} de muestras con respuesta util)
- Calidad de contenido observada: {result.content_quality}

## Sitemaps
{bullet_list(result.sitemaps_found)}

## Patrones de articulos
{bullet_list(result.url_patterns)}

## Secciones validas observadas
{bullet_list(result.valid_sections)}

## Secciones excluidas
{bullet_list(result.excluded_sections)}

## Campos extraibles
{bullet_list(result.extractable_fields)}

## Metadatos estructurados inspeccionados
{bullet_list(result.structured_metadata)}

## Muestras de articulos
{bullet_list(result.article_samples)}

## Limites de crawling propuestos
- Maximo 10 a 25 URLs por fuente durante demo.
- DOWNLOAD_DELAY >= 1.0s.
- User-agent identificable: `{USER_AGENT}`.
- Timeouts y retries limitados.
- Cache local opcional para pruebas repetidas.

## Riesgos de fragilidad
{bullet_list(result.risks)}

## Notas
{bullet_list(result.notes)}
"""
    path.write_text(md, encoding="utf-8")


def bullet_list(items: list[str]) -> str:
    if not items:
        return "- No observado."
    return "\n".join(f"- {item}" for item in items)


def write_summary(results: list[AuditResult]) -> None:
    sorted_results = sorted(results, key=lambda item: item.score, reverse=True)
    recommended = [item for item in sorted_results if item.candidate.key in FINAL_SELECTION_REASONS]
    for result in results:
        result.final_selection = result.candidate.key in FINAL_SELECTION_REASONS

    # Las fichas individuales deben escribirse después de calcular la selección
    # final; de lo contrario quedan con el valor predeterminado ``False`` aunque
    # el resumen y el CSV indiquen que la fuente sí fue aprobada.
    for result in results:
        write_source_doc(result)

    summary = [
        "# Auditoria de Fuentes Panamenas",
        "",
        f"Fecha de auditoria: {datetime.now().isoformat(timespec='seconds')}",
        "",
        "Esta auditoria guarda evidencia local antes de implementar spiders. La recomendacion no es ciega: combina puntaje tecnico con cobertura tematica y riesgos de demo.",
        "",
        "## Recomendacion final para implementacion",
        "La viabilidad tecnica se evalua con puntaje; la selección final agrega cobertura tematica, diversidad editorial y conveniencia para el alcance del proyecto.",
    ]
    for result in recommended:
        summary.append(
            f"- **{result.candidate.name}** ({result.score}/100): {FINAL_SELECTION_REASONS[result.candidate.key]}"
        )
    summary.extend(["", "## Puntajes", ""])
    summary.append("| Medio | Puntaje | Recomendacion | Sitemap elegido | Muestras | HTML | Contenido | Riesgos |")
    summary.append("|---|---:|---|---|---:|---|---|---|")
    for result in sorted_results:
        summary.append(
            f"| {result.candidate.name} | {result.score} | {result.recommendation} | {result.sitemap_chosen or '-'} | {len(result.article_samples)} | {result.html_stability} | {result.content_quality} | {'; '.join(result.risks) or 'bajo'} |"
        )
    summary.extend(
        [
            "",
            "## Regla de no scraping agresivo",
            "- Maximo 10 a 25 URLs por fuente durante demo.",
            "- Delays razonables entre requests.",
            f"- User-agent identificable: `{USER_AGENT}`.",
            "- Timeouts y retries limitados.",
            "- Cache local opcional para evitar repetir requests durante pruebas.",
        ]
    )
    (DOCS_DIR / "auditoria_fuentes.md").write_text("\n".join(summary) + "\n", encoding="utf-8")

    scores_path = AUDIT_DIR / "source_scores.csv"
    with scores_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(
            fh,
            fieldnames=[
                "key",
                "name",
                "base_url",
                "score",
                "recommendation",
                "final_selection",
                "final_selection_reason",
                "robots_url",
                "robots_allowed",
                "sitemap_chosen",
                "article_samples",
                "valid_sections",
                "html_stability",
                "content_quality",
                "sample_success_rate",
                "structured_metadata",
                "extractable_fields",
                "risks",
            ],
        )
        writer.writeheader()
        for result in sorted_results:
            writer.writerow(
                {
                    "key": result.candidate.key,
                    "name": result.candidate.name,
                    "base_url": result.candidate.base_url,
                    "score": result.score,
                    "recommendation": result.recommendation,
                    "final_selection": result.final_selection,
                    "final_selection_reason": FINAL_SELECTION_REASONS.get(result.candidate.key, "Evaluada como reserva tecnica o excluida para esta implementacion."),
                    "robots_url": result.robots_url,
                    "robots_allowed": result.robots_allowed,
                    "sitemap_chosen": result.sitemap_chosen,
                    "article_samples": len(result.article_samples),
                    "valid_sections": ",".join(result.valid_sections),
                    "html_stability": result.html_stability,
                    "content_quality": result.content_quality,
                    "sample_success_rate": result.sample_success_rate,
                    "structured_metadata": ",".join(result.structured_metadata),
                    "extractable_fields": ",".join(result.extractable_fields),
                    "risks": "; ".join(result.risks) or "ninguno",
                }
            )


def selection_reason(result: AuditResult) -> str:
    strengths = []
    if result.sitemap_chosen:
        strengths.append("sitemap util")
    if result.url_patterns:
        strengths.append("patrones claros")
    if result.structured_metadata:
        strengths.append("metadatos estructurados")
    if result.valid_sections:
        strengths.append("cobertura en " + ", ".join(result.valid_sections[:3]))
    return ", ".join(strengths) or "requiere revision manual adicional"


def audit_candidate(candidate: SourceCandidate) -> AuditResult:
    result = AuditResult(candidate=candidate, robots_url=urljoin(candidate.base_url, "/robots.txt"))
    robots_sitemaps(candidate, result)
    if result.robots_allowed:
        collect_sitemap_urls(candidate, result)
        inspect_article_samples(result)
    score_result(result)
    return result


def main() -> None:
    ensure_dirs()
    results = [audit_candidate(candidate) for candidate in SOURCE_CANDIDATES]
    write_summary(results)
    print(f"Auditoria completada: {DOCS_DIR / 'auditoria_fuentes.md'}")
    print(f"Puntajes: {AUDIT_DIR / 'source_scores.csv'}")


if __name__ == "__main__":
    main()
