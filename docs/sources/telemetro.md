# Telemetro

- Base URL: https://www.telemetro.com
- robots.txt: https://www.telemetro.com/robots.txt
- Estado robots: 200
- Permitido por robots para user-agent academico: si
- Sitemaps encontrados: 5
- Sitemap elegido: https://www.telemetro.com/sitemap/news-full/sitemap-index.xml
- Tipo de sitemap revisado: sitemapindex
- Puntaje: 100
- Recomendacion: incluir

## Sitemaps
- https://www.telemetro.com/sitemap/images-full/sitemap-index.xml
- https://www.telemetro.com/sitemap/news-full/sitemap-index.xml
- https://www.telemetro.com/sitemap/groupers-full/sitemap-index.xml
- https://www.telemetro.com/sitemap.xml
- https://www.telemetro.com/sitemap-news.xml

## Patrones de articulos
- /internacionales/{slug-or-article}
- /mundial-2026/{slug-or-article}
- /nacionales/{slug-or-article}

## Secciones validas observadas
- internacionales
- mundial-2026
- nacionales

## Secciones excluidas
- autor
- tag
- tema
- login
- rss
- secciones sin patron de articulo

## Campos extraibles
- author
- canonical_url
- image
- text
- title

## Metadatos estructurados inspeccionados
- JSON-LD
- Open Graph
- canonical URL
- meta description
- schema.org NewsArticle/Article

## Muestras de articulos
- https://www.telemetro.com/internacionales/mundial-2026-piden-responsabilidad-la-aficion-cuatro-muertes-los-festejos-mexico-n6084159
- https://www.telemetro.com/nacionales/loteria-fiscal-del-mef-2026-conoce-las-fechas-y-lugares-donde-se-realizaran-los-sorteos-region-n6084156
- https://www.telemetro.com/mundial-2026/mundial-2026-partidos-octavos-final-este-sabado-4-julio-n6084155
- https://www.telemetro.com/nacionales/hieren-arma-blanca-estudiante-del-colegio-jose-guardia-vega-colon-n6084153
- https://www.telemetro.com/nacionales/lanzan-una-arepa-venezuela-apoyar-los-afectados-los-terremotos-n6084151
- https://www.telemetro.com/nacionales/unachi-elimina-sobresueldos-y-anuncia-recorte-gastos-medidas-austeridad-n6084150
- https://www.telemetro.com/nacionales/meduca-abre-inscripciones-docentes-laborar-areas-comarcales-2026-n6084149
- https://www.telemetro.com/nacionales/iglesia-panamena-donara-ofrendas-damnificados-venezuela-n6084147

## Limites de crawling propuestos
- Maximo 10 a 25 URLs por fuente durante demo.
- DOWNLOAD_DELAY >= 1.0s.
- User-agent identificable: `PanamaNewsSemestralBot/0.1 (+academic source audit; contact: local-demo)`.
- Timeouts y retries limitados.
- Cache local opcional para pruebas repetidas.

## Riesgos de fragilidad
- No observado.

## Notas
- evidencia de sitemaps guardada en data/audit/sitemap_samples/telemetro_sitemap_samples.json
