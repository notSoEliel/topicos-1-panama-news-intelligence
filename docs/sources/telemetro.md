# Telemetro

- Base URL: https://www.telemetro.com
- robots.txt: https://www.telemetro.com/robots.txt
- Estado robots: 200
- Permitido por robots para user-agent academico: si
- Sitemaps encontrados: 5
- Sitemap elegido: https://www.telemetro.com/sitemap-news.xml
- Tipo de sitemap revisado: sitemapindex
- Puntaje: 99
- Recomendacion: incluir
- Seleccion final para spiders: si
- Justificacion de seleccion: Incluida por cobertura nacional y actualidad, metadatos estructurados y un sitemap de noticias util.
- Estabilidad HTML observada: alta (100% de muestras con respuesta util)
- Calidad de contenido observada: media

## Sitemaps
- https://www.telemetro.com/sitemap/images-full/sitemap-index.xml
- https://www.telemetro.com/sitemap/news-full/sitemap-index.xml
- https://www.telemetro.com/sitemap/groupers-full/sitemap-index.xml
- https://www.telemetro.com/sitemap.xml
- https://www.telemetro.com/sitemap-news.xml

## Patrones de articulos
- /nacionales/{slug-or-article}
- /reportajes/{slug-or-article}

## Secciones validas observadas
- nacionales
- reportajes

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
- https://www.telemetro.com/nacionales/mariano-rivera-lanza-mos-heat-su-linea-salsas-picantes-n6085342
- https://www.telemetro.com/nacionales/mas-260-hidrantes-la-chorrera-presentan-fallas-n6085341
- https://www.telemetro.com/nacionales/panama-presentara-su-estrategia-nacional-inteligencia-artificial-n6085340
- https://www.telemetro.com/nacionales/anuncian-apertura-del-mariposario-del-parque-natural-metropolitano-n6085339
- https://www.telemetro.com/reportajes/nacionales/mentes-brillantes-leo-cerrud-medico-panameno-reconocido-la-revista-forbes-n6085338
- https://www.telemetro.com/internacionales/las-huellas-la-tragedia-n6085337
- https://www.telemetro.com/nacionales/embajador-ee-uu-kevin-marino-cabrera-responde-denuncia-la-diputada-patsy-lee-n6085335
- https://www.telemetro.com/nacionales/escuela-jose-santos-puga-adopta-medidas-denuncias-venta-drogas-n6085333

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
