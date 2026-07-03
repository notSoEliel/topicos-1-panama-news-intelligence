"""Runner programatico para spiders aprobados."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings

from src.ingestion.spiders.news_spider import ApprovedNewsSpider


ROOT = Path(__file__).resolve().parents[2]


def run_live_scraping(source_keys: list[str] | None = None, limit_per_source: int = 10) -> pd.DataFrame:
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
    return df


if __name__ == "__main__":
    frame = run_live_scraping(limit_per_source=5)
    print(f"Articulos extraidos: {len(frame)}")
