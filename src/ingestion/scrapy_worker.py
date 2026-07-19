"""Proceso aislado para ejecutar una corrida Scrapy sin reutilizar Twisted."""

from __future__ import annotations

import argparse
from pathlib import Path

from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings

from src.ingestion.spiders.news_spider import ApprovedNewsSpider


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    parser.add_argument("--source-keys", default="")
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--window-hours", type=int, default=72)
    args = parser.parse_args()

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        output.unlink()

    settings = get_project_settings()
    settings.setmodule("src.ingestion.settings")
    settings.set("FEEDS", {str(output): {"format": "jsonlines", "encoding": "utf-8", "overwrite": True}})
    process = CrawlerProcess(settings=settings)
    process.crawl(
        ApprovedNewsSpider,
        source_keys=args.source_keys,
        limit_per_source=args.limit,
        window_hours=args.window_hours,
    )
    process.start()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
