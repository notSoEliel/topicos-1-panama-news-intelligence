"""Runner programatico para spiders aprobados."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings

from src.ingestion.spiders.news_spider import ApprovedNewsSpider
from src.ingestion.sources import APPROVED_SOURCES


ROOT = Path(__file__).resolve().parents[2]


def run_live_scraping(
    source_keys: list[str] | None = None,
    limit_per_source: int = 10,
    window_hours: int = 72,
) -> pd.DataFrame:
    output = ROOT / "data" / "raw" / "live_articles.jsonl"
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        output.unlink()

    settings = get_project_settings()
    settings.setmodule("src.ingestion.settings")
    settings.set("FEEDS", {str(output): {"format": "jsonlines", "encoding": "utf-8", "overwrite": True}})
    process = CrawlerProcess(settings=settings)
    process.crawl(
        ApprovedNewsSpider,
        source_keys=",".join(source_keys or []),
        limit_per_source=limit_per_source,
        window_hours=window_hours,
    )
    process.start()

    records = []
    if output.exists():
        with output.open(encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    records.append(json.loads(line))
    df = pd.DataFrame(records)
    processed = ROOT / "data" / "processed" / "live_articles.csv"
    processed.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(processed, index=False)
    selected = source_keys or list(APPROVED_SOURCES)
    coverage = []
    for source_key in selected:
        source_frame = df[df["source_key"].eq(source_key)] if not df.empty and "source_key" in df.columns else pd.DataFrame()
        published = pd.to_datetime(source_frame.get("published_at_utc"), errors="coerce", utc=True) if not source_frame.empty else pd.Series(dtype="datetime64[ns, UTC]")
        latest = published.max() if not published.empty else pd.NaT
        oldest = published.min() if not published.empty else pd.NaT
        age_hours = None if pd.isna(latest) else round((pd.Timestamp.now(tz="UTC") - latest).total_seconds() / 3600, 2)
        coverage.append(
            {
                "source_key": source_key,
                "articles_extracted": int(len(source_frame)),
                "latest_article_at_utc": latest.isoformat() if not pd.isna(latest) else "",
                "oldest_article_at_utc": oldest.isoformat() if not pd.isna(oldest) else "",
                "freshness_hours": age_hours,
                "window_hours": window_hours,
                "is_stale": bool(age_hours is None or age_hours > window_hours),
                "scraping_status": "ok" if len(source_frame) else "sin datos recientes",
            }
        )
    df.attrs["source_coverage"] = coverage
    df.attrs["window_hours"] = window_hours
    return df


if __name__ == "__main__":
    frame = run_live_scraping(limit_per_source=5)
    print(f"Articulos extraidos: {len(frame)}")
