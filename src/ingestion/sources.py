"""Fuentes aprobadas tras auditoria tecnica."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ApprovedSource:
    key: str
    name: str
    base_url: str
    sitemap_url: str
    allowed_sections: tuple[str, ...]
    url_patterns: tuple[str, ...]


APPROVED_SOURCES: dict[str, ApprovedSource] = {
    "telemetro": ApprovedSource(
        key="telemetro",
        name="Telemetro",
        base_url="https://www.telemetro.com",
        sitemap_url="https://www.telemetro.com/sitemap/news-full/sitemap-index.xml",
        allowed_sections=("nacionales", "actualidad", "politica", "economia", "internacionales"),
        url_patterns=(r"-n\d+$",),
    ),
    "la_prensa": ApprovedSource(
        key="la_prensa",
        name="La Prensa",
        base_url="https://www.prensa.com",
        sitemap_url="https://www.prensa.com/arc/outboundfeeds/news-sitemap/?outputType=xml",
        allowed_sections=("politica", "judiciales", "sociedad", "economia", "vivir", "deportes"),
        url_patterns=(r"/[a-z0-9-]+/[a-z0-9-]+/?$",),
    ),
    "panama_america": ApprovedSource(
        key="panama_america",
        name="Panama America",
        base_url="https://www.panamaamerica.com.pa",
        sitemap_url="https://www.panamaamerica.com.pa/sitemap_google_news.xml",
        allowed_sections=("politica", "sociedad", "sucesos", "provincias", "aldea-global"),
        url_patterns=(r"/[a-z0-9-]+/[a-z0-9-]+-\d{5,}$", r"/[a-z0-9-]+/[a-z0-9-]+$"),
    ),
    "mi_diario": ApprovedSource(
        key="mi_diario",
        name="Mi Diario",
        base_url="https://www.midiario.com",
        sitemap_url="https://www.midiario.com/arc/outboundfeeds/news-sitemap/?outputType=xml",
        allowed_sections=("nacionales", "policiales", "loterias", "farandula", "deportivas"),
        url_patterns=(r"/[a-z0-9-]+/[a-z0-9-]+/?$",),
    ),
    "metro_libre": ApprovedSource(
        key="metro_libre",
        name="Metro Libre",
        base_url="https://www.metrolibre.com",
        sitemap_url="https://www.metrolibre.com/sitemapforgoogle.xml",
        allowed_sections=("nacionales", "politica", "economia", "deportes", "internacionales"),
        url_patterns=(r"/[a-z0-9-]+/[a-z0-9-]+-[A-Z]{1,3}\d{5,}$",),
    ),
}


DEFAULT_SOURCE_KEYS = tuple(APPROVED_SOURCES)
