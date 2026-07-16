# TVN

- Base URL: https://www.tvn-2.com
- robots.txt: https://www.tvn-2.com/robots.txt
- Estado robots: 200
- Permitido por robots para user-agent academico: si
- Sitemaps encontrados: 1
- Sitemap elegido: https://www.tvn-2.com/tvn_sitemap_contents_2008_12.xml
- Tipo de sitemap revisado: sitemapindex
- Puntaje: 91
- Recomendacion: incluir
- Seleccion final para spiders: no
- Justificacion de seleccion: Reserva tecnica o exclusion para esta implementacion.
- Estabilidad HTML observada: alta (100% de muestras con respuesta util)
- Calidad de contenido observada: baja

## Sitemaps
- https://tvn-2.com/tvn_sitemap_index.xml

## Patrones de articulos
- /tvmax/{slug-or-article}

## Secciones validas observadas
- tvmax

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
- https://www.tvn-2.com/tvmax/mas-deportes/barcelona-real-madrid-visitaran-rivales_1_1983375.html
- https://www.tvn-2.com/tvmax/mas-deportes/municipal-guatemala-entrena_1_1983376.html
- https://www.tvn-2.com/tvmax/mas-deportes/dan-uniformes-seleccion-beisbol-mayor_1_1983377.html
- https://www.tvn-2.com/tvmax/mas-deportes/cesar-barria-logro-meta_1_1983378.html
- https://www.tvn-2.com/tvmax/mas-deportes/panamenos-alzan-vistoria-ko-drogas_1_1983379.html
- https://www.tvn-2.com/tvmax/mas-deportes/conferencia-prensa-campeonato-futbol-femenino_1_1983380.html
- https://www.tvn-2.com/tvmax/mas-deportes/pesaje-oficial-boxeadores-ko-drogas_1_1983381.html
- https://www.tvn-2.com/tvmax/mas-deportes/chemito-vengara-derrota-torito_1_1983382.html

## Limites de crawling propuestos
- Maximo 10 a 25 URLs por fuente durante demo.
- DOWNLOAD_DELAY >= 1.0s.
- User-agent identificable: `PanamaNewsSemestralBot/0.1 (+academic source audit; contact: local-demo)`.
- Timeouts y retries limitados.
- Cache local opcional para pruebas repetidas.

## Riesgos de fragilidad
- No observado.

## Notas
- evidencia de sitemaps guardada en data/audit/sitemap_samples/tvn_sitemap_samples.json
