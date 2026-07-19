# Flujo de Scraping

Fecha de referencia: 18 de julio de 2026.

## Principio

El proyecto no hace scraping agresivo ni scraping generico de portada. Primero audita fuentes y luego implementa spiders para fuentes aprobadas.

## Auditoria

`src/audit/run_source_audit.py` evalua:

- `robots.txt`
- sitemaps declarados
- muestras de sitemap
- patrones de URL
- secciones validas
- metadatos estructurados
- campos extraibles
- riesgos de fragilidad

La evidencia queda en `docs/sources/` y `data/audit/`.

## Fuentes aprobadas

`src/ingestion/sources.py` define:

- `base_url`
- `sitemap_url`
- `allowed_sections`
- `url_patterns`
- selectores por fuente para titulo, fecha, autor y texto

## Spider

`ApprovedNewsSpider` en `src/ingestion/spiders/news_spider.py`:

1. Lee sitemap auditado.
2. Maneja XML y XML comprimido `.gz`.
3. Limita sitemaps anidados.
4. Valida dominio, seccion y patron de URL.
5. Extrae campos con selectores por fuente.
6. Lee JSON-LD cuando existe.
7. Normaliza y emite items.

## Configuracion no agresiva

`src/ingestion/settings.py` activa:

- `ROBOTSTXT_OBEY = True`
- `DOWNLOAD_DELAY = 1.0`
- `CONCURRENT_REQUESTS_PER_DOMAIN = 1`
- `DOWNLOAD_TIMEOUT = 15`
- `RETRY_TIMES = 1`
- cache HTTP local

## Salidas

- `data/raw/live_articles.jsonl`
- `data/processed/live_articles.csv`

## Lo que no hace

- No usa RSS como fallback automatico.
- No usa BeautifulSoup como motor base.
- No reemplaza fallas del live scraping con dataset local de forma silenciosa.
