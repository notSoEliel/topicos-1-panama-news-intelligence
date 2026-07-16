"""Identidades estables para artículos y observaciones del modelo histórico."""

from __future__ import annotations

import hashlib


def article_key(canonical_url: object, fallback: object = "") -> str:
    value = str(canonical_url or fallback or "").strip()
    return hashlib.sha1(value.encode("utf-8")).hexdigest()[:16]


def observation_key(run_id: object, article_id: object, index: int = 0) -> str:
    value = f"{run_id}|{article_id}|{index}"
    return hashlib.sha1(value.encode("utf-8")).hexdigest()[:16]
