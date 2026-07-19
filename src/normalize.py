"""Normalizacion de articulos a un contrato comun."""

from __future__ import annotations

import html
import re
from datetime import datetime, timezone
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

from dateutil import parser as date_parser


MOJIBAKE = {
    "Ã¡": "á",
    "Ã©": "é",
    "Ã­": "í",
    "Ã³": "ó",
    "Ãº": "ú",
    "Ã±": "ñ",
    "Ã": "Á",
    "Ã‰": "É",
    "Ã": "Í",
    "Ã“": "Ó",
    "Ãš": "Ú",
    "Ã‘": "Ñ",
    "Â¿": "¿",
    "Â¡": "¡",
    "Â": "",
}

ESCAPED_UNICODE = re.compile(r"\\u([0-9a-fA-F]{4})")


def clean_text(value: object) -> str:
    text = " ".join(str(value or "").split())
    for broken, fixed in MOJIBAKE.items():
        text = text.replace(broken, fixed)
    text = ESCAPED_UNICODE.sub(lambda match: chr(int(match.group(1), 16)), text)
    text = text.replace(r"\/", "/")
    text = html.unescape(text)
    return text


def normalize_author(value: object) -> str:
    """Conserva el nombre visible y elimina correo, handles y separadores editoriales."""

    author = clean_text(value)
    if not author:
        return "No identificado"
    author = re.split(r"\s*(?:/|\||·|;)\s*|@", author, maxsplit=1)[0].strip()
    if len(author) < 2 or not re.search(r"[A-Za-zÁÉÍÓÚáéíóúÑñ]", author):
        return "No identificado"
    folded = author.casefold().replace("ó", "o").replace("é", "e")
    if folded in {"redaccion", "redacción", "redaccion efe", "redacción efe"}:
        return "Redacción EFE" if "efe" in folded else "Redacción"
    if folded == "afp":
        return "AFP"
    return author or "No identificado"


PANAMA_TZ = ZoneInfo("America/Panama")


def parse_date(value: object) -> datetime | None:
    text = clean_text(value)
    if not text:
        return None
    try:
        parsed = date_parser.parse(text.replace("Z", "+00:00"), fuzzy=True)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=PANAMA_TZ)
        return parsed.astimezone(timezone.utc)
    except Exception:
        return None


def section_from_url(url: str) -> str:
    parts = [part for part in urlparse(url).path.split("/") if part]
    return parts[0].replace("-", " ").title() if parts else "General"


def normalize_article(raw: dict) -> dict:
    title = clean_text(raw.get("title")) or "Sin titulo"
    text = clean_text(raw.get("text")) or clean_text(raw.get("description"))
    url = clean_text(raw.get("canonical_url")) or clean_text(raw.get("url"))
    published_at = parse_date(raw.get("published_at"))
    category_original = clean_text(raw.get("section")) or section_from_url(url)
    author = normalize_author(raw.get("author"))
    if len(author) > 80:
        author = "No identificado"
    return {
        "title": title,
        "source": clean_text(raw.get("source")),
        "source_key": clean_text(raw.get("source_key")),
        "url": url,
        "canonical_url": url,
        "published_at": published_at.isoformat(timespec="seconds") if published_at else None,
        "published_at_utc": published_at.isoformat(timespec="seconds") if published_at else None,
        "published_at_panama": published_at.astimezone(PANAMA_TZ).isoformat(timespec="seconds") if published_at else None,
        "category_original": category_original,
        "author": author,
        "text": text,
        "description": clean_text(raw.get("description")),
        "image": clean_text(raw.get("image")),
        "extraction_method": clean_text(raw.get("extraction_method")) or "scrapy_sitemap_spider",
        "word_count": len(re.findall(r"\w+", text)) if text else len(title.split()),
    }
