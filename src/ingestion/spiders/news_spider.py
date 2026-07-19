"""Spider Scrapy basado en sitemaps auditados, sin RSS fallback."""

from __future__ import annotations

import json
import re
import gzip
from datetime import datetime, timedelta, timezone
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

import scrapy

from src.ingestion.sources import APPROVED_SOURCES, ApprovedSource
from src.normalize import clean_text, normalize_article


class ApprovedNewsSpider(scrapy.Spider):
    name = "approved_news"

    def __init__(self, source_keys: str = "", limit_per_source: int = 10, window_hours: int = 72, *args, **kwargs):
        super().__init__(*args, **kwargs)
        keys = [key.strip() for key in source_keys.split(",") if key.strip()] if source_keys else list(APPROVED_SOURCES)
        self.sources = [APPROVED_SOURCES[key] for key in keys if key in APPROVED_SOURCES]
        self.limit_per_source = max(1, min(int(limit_per_source), 25))
        self.window_hours = max(1, min(int(window_hours), 168))
        self.cutoff_utc = datetime.now(timezone.utc) - timedelta(hours=self.window_hours)
        self.seen_by_source = {source.key: 0 for source in self.sources}
        self.nested_sitemaps_seen = {source.key: 0 for source in self.sources}
        self.candidates_by_source = {source.key: 0 for source in self.sources}

    def start_requests(self):
        for source in self.sources:
            yield scrapy.Request(
                source.sitemap_url,
                callback=self.parse_sitemap,
                cb_kwargs={"source": source},
                meta={"source_key": source.key},
            )

    async def start(self):
        for request in self.start_requests():
            yield request

    def parse_sitemap(self, response: scrapy.http.Response, source: ApprovedSource):
        locs = self._sitemap_locs(response)
        for loc, lastmod in locs:
            url = clean_text(loc)
            if not url:
                continue
            if url.endswith(".xml") or url.endswith(".xml.gz"):
                if self.seen_by_source[source.key] < self.limit_per_source and self.nested_sitemaps_seen[source.key] < 4:
                    self.nested_sitemaps_seen[source.key] += 1
                    yield response.follow(url, callback=self.parse_sitemap, cb_kwargs={"source": source})
                continue
            if self.seen_by_source[source.key] >= self.limit_per_source:
                break
            if self._is_article_url(url, source):
                self.candidates_by_source[source.key] += 1
                if self.candidates_by_source[source.key] > self.limit_per_source * 8:
                    break
                sitemap_date = self._parse_sitemap_date(lastmod)
                if sitemap_date and sitemap_date < self.cutoff_utc:
                    continue
                yield response.follow(
                    url,
                    callback=self.parse_article,
                    cb_kwargs={"source": source},
                    meta={"sitemap_lastmod": lastmod or "", "source_key": source.key},
                )

    def parse_article(self, response: scrapy.http.Response, source: ApprovedSource):
        raw = {
            "source": source.name,
            "source_key": source.key,
            "url": response.url,
            "canonical_url": response.css("link[rel='canonical']::attr(href)").get() or response.url,
            "title": self._first(
                *self._select_first(response, source.title_selectors),
                response.css("title::text").get(),
            ),
            "description": self._first(
                response.css("meta[name='description']::attr(content)").get(),
                response.css("meta[property='og:description']::attr(content)").get(),
            ),
            "published_at": self._first(
                *self._select_first(response, source.date_selectors),
            ),
            "author": self._first(
                *self._select_first(response, source.author_selectors),
            ),
            "image": response.css("meta[property='og:image']::attr(content)").get(),
            "section": self._section(response, source),
            "text": self._article_text(response, source),
            "extraction_method": f"scrapy_sitemap_spider:{source.key}",
            "scraped_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "sitemap_lastmod": response.meta.get("sitemap_lastmod", ""),
            "source_window_hours": self.window_hours,
        }
        jsonld = self._jsonld_article(response)
        raw.update({key: value for key, value in jsonld.items() if value and not raw.get(key)})
        article = normalize_article(raw)
        published_at = article.get("published_at_utc")
        article_time = self._parse_sitemap_date(published_at)
        if (
            article["title"] != "Sin titulo"
            and article["word_count"] >= 25
            and article_time is not None
            and article_time >= self.cutoff_utc
            and self.seen_by_source[source.key] < self.limit_per_source
        ):
            self.seen_by_source[source.key] += 1
            yield article

    def _is_article_url(self, url: str, source: ApprovedSource) -> bool:
        parsed = urlparse(url)
        host = parsed.netloc.replace("www.", "")
        source_host = urlparse(source.base_url).netloc.replace("www.", "")
        if source_host not in host:
            return False
        parts = [part for part in parsed.path.split("/") if part]
        if not parts or parts[0] not in source.allowed_sections:
            return False
        if any(token in parsed.path.lower() for token in ("/autor/", "/tag/", "/tema/", "/login", "/rss")):
            return False
        return any(re.search(pattern, parsed.path, re.I) for pattern in source.url_patterns)

    def _section(self, response: scrapy.http.Response, source: ApprovedSource) -> str:
        section = response.css("meta[property='article:section']::attr(content)").get()
        if section:
            return clean_text(section)
        parts = [part for part in urlparse(response.url).path.split("/") if part]
        return parts[0].replace("-", " ").title() if parts else source.name

    def _article_text(self, response: scrapy.http.Response, source: ApprovedSource) -> str:
        for selector in source.text_selectors:
            paragraphs = response.css(selector).getall()
            cleaned = [clean_text(text) for text in paragraphs]
            text = " ".join(item for item in cleaned if len(item) > 30)
            if len(text.split()) >= 25:
                return text
        return ""

    def _jsonld_article(self, response: scrapy.http.Response) -> dict:
        for script in response.css("script[type='application/ld+json']::text").getall():
            try:
                data = json.loads(script)
            except json.JSONDecodeError:
                continue
            nodes = data if isinstance(data, list) else [data]
            for node in nodes:
                if not isinstance(node, dict):
                    continue
                graph = node.get("@graph")
                if isinstance(graph, list):
                    nodes.extend(item for item in graph if isinstance(item, dict))
                node_type = node.get("@type", "")
                if isinstance(node_type, list):
                    type_text = " ".join(node_type)
                else:
                    type_text = str(node_type)
                if "Article" not in type_text and "NewsArticle" not in type_text:
                    continue
                author = node.get("author", "")
                if isinstance(author, dict):
                    author = author.get("name", "")
                elif isinstance(author, list):
                    author = next(
                        (
                            item.get("name", "") if isinstance(item, dict) else item
                            for item in author
                            if (item.get("name", "") if isinstance(item, dict) else item)
                        ),
                        "",
                    )
                image = node.get("image", "")
                if isinstance(image, list):
                    image = image[0] if image else ""
                if isinstance(image, dict):
                    image = image.get("url", "")
                return {
                    "title": node.get("headline", ""),
                    "description": node.get("description", ""),
                    "published_at": node.get("datePublished", ""),
                    "author": author,
                    "image": image,
                    "section": node.get("articleSection", ""),
                }
        return {}

    def _sitemap_locs(self, response: scrapy.http.Response) -> list[tuple[str, str]]:
        try:
            text = response.text
        except Exception:
            body = response.body
            if response.url.endswith(".gz") or body[:2] == b"\x1f\x8b":
                try:
                    body = gzip.decompress(body)
                except OSError:
                    pass
            text = body.decode("utf-8", errors="replace")
        selector = scrapy.Selector(text=text, type="xml")
        entries = []
        for node in selector.xpath("//*[local-name()='url' or local-name()='sitemap']"):
            loc = node.xpath("./*[local-name()='loc']/text()").get()
            lastmod = node.xpath("./*[local-name()='lastmod']/text()").get() or ""
            if loc:
                entries.append((loc, lastmod))
        if not entries:
            entries = [(loc, "") for loc in selector.xpath("//*[local-name()='loc']/text()").getall()]
        return sorted(entries, key=lambda item: self._parse_sitemap_date(item[1]) or datetime.min.replace(tzinfo=timezone.utc), reverse=True)

    def _parse_sitemap_date(self, value: object) -> datetime | None:
        text = clean_text(value)
        if not text:
            return None
        try:
            parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=ZoneInfo("America/Panama"))
            return parsed.astimezone(timezone.utc)
        except ValueError:
            return None

    def _first(self, *values: object) -> str:
        for value in values:
            text = clean_text(value)
            if text:
                return text
        return ""

    def _select_first(self, response: scrapy.http.Response, selectors: tuple[str, ...]) -> list[str]:
        values = []
        for selector in selectors:
            value = response.css(selector).get()
            if value:
                values.append(value)
        return values
