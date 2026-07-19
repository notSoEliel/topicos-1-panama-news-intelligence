# La Prensa

- Base URL: https://www.prensa.com
- robots.txt: https://www.prensa.com/robots.txt
- Estado robots: 200
- Permitido por robots para user-agent academico: si
- Sitemaps encontrados: 2
- Sitemap elegido: https://www.prensa.com/arc/outboundfeeds/news-sitemap/?outputType=xml
- Tipo de sitemap revisado: urlset
- Puntaje: 93
- Recomendacion: incluir
- Seleccion final para spiders: si
- Justificacion de seleccion: Incluida por cobertura politica, judicial y economica, con estructura editorial consistente.
- Estabilidad HTML observada: alta (100% de muestras con respuesta util)
- Calidad de contenido observada: alta

## Sitemaps
- https://www.prensa.com/arc/outboundfeeds/sitemap?outputType=xml
- https://www.prensa.com/arc/outboundfeeds/news-sitemap/?outputType=xml

## Patrones de articulos
- /opinion/{slug-or-article}

## Secciones validas observadas
- opinion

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
- https://www.prensa.com/opinion/el-missing-middle-del-missing-middle/
- https://www.prensa.com/opinion/tos-ferina-proteger-a-los-mas-pequenos-es-tarea-de-todos/
- https://www.prensa.com/opinion/tormenta-en-el-mastil-crisis-en-la-amp/
- https://www.prensa.com/opinion/el-voto-fue-claro-en-la-universidad-de-panama/
- https://www.prensa.com/opinion/la-sala-quinta-cumpliria-27-anos-en-julio/
- https://www.prensa.com/opinion/el-financiamiento-privado-de-la-democracia/
- https://www.prensa.com/opinion/la-ley-china-que-trasciende-sus-fronteras/
- https://www.prensa.com/opinion/la-transformacion-historica-que-cambio-el-destino-de-china/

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
