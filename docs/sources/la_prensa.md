# La Prensa

- Base URL: https://www.prensa.com
- robots.txt: https://www.prensa.com/robots.txt
- Estado robots: 200
- Permitido por robots para user-agent academico: si
- Sitemaps encontrados: 2
- Sitemap elegido: https://www.prensa.com/arc/outboundfeeds/news-sitemap/?outputType=xml
- Tipo de sitemap revisado: urlset
- Puntaje: 100
- Recomendacion: incluir

## Sitemaps
- https://www.prensa.com/arc/outboundfeeds/sitemap?outputType=xml
- https://www.prensa.com/arc/outboundfeeds/news-sitemap/?outputType=xml

## Patrones de articulos
- /judiciales/{slug-or-article}
- /loterias/{slug-or-article}
- /notas-de-prensa/{slug-or-article}
- /politica/{slug-or-article}
- /vivir/{slug-or-article}

## Secciones validas observadas
- judiciales
- loterias
- notas-de-prensa
- politica
- vivir

## Secciones excluidas
- autor
- tag
- tema
- login
- rss
- secciones sin patron de articulo

## Campos extraibles
- canonical_url
- image
- published_at
- text
- title

## Metadatos estructurados inspeccionados
- JSON-LD
- Open Graph
- article:published_time
- canonical URL
- meta description
- schema.org NewsArticle/Article

## Muestras de articulos
- https://www.prensa.com/loterias/gordito-del-zodiaco-del-3-de-julio-de-2026/
- https://www.prensa.com/politica/mulino-asistira-a-toma-de-posesion-de-fujimori-reimpulsar-el-tlc-estara-en-la-agenda/
- https://www.prensa.com/vivir/el-calor-extremo-llego-para-quedarse-esto-explican-los-expertos-sobre-panama/
- https://www.prensa.com/notas-de-prensa/trabajos-de-mantenimiento-en-la-red-electrica-del-6-al-12-de-julio-de-2026/
- https://www.prensa.com/judiciales/hallan-sin-vida-a-exsubdirector-del-ifarhu-y-representante-de-barrio-colon/
- https://www.prensa.com/sociedad/meduca-declara-desierta-la-licitacion-de-2685-millones-para-comprar-laptops-para-estudiantes/
- https://www.prensa.com/deportes/el-vuelo-tricolor-la-camiseta-de-colombia-rinde-homenaje-al-realismo-magico-y-a-su-biodiversidad/
- https://www.prensa.com/sociedad/presentan-impugnacion-a-elecciones-en-la-universidad-de-panama-y-frenan-proclamacion-del-virtual-ganador/

## Limites de crawling propuestos
- Maximo 10 a 25 URLs por fuente durante demo.
- DOWNLOAD_DELAY >= 1.0s.
- User-agent identificable: `PanamaNewsSemestralBot/0.1 (+academic source audit; contact: local-demo)`.
- Timeouts y retries limitados.
- Cache local opcional para pruebas repetidas.

## Riesgos de fragilidad
- No observado.

## Notas
- evidencia de sitemaps guardada en data/audit/sitemap_samples/la_prensa_sitemap_samples.json
