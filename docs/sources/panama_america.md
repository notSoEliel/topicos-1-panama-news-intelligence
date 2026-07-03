# Panama America

- Base URL: https://www.panamaamerica.com.pa
- robots.txt: https://www.panamaamerica.com.pa/robots.txt
- Estado robots: 200
- Permitido por robots para user-agent academico: si
- Sitemaps encontrados: 2
- Sitemap elegido: https://www.panamaamerica.com.pa/sitemap_google_news.xml
- Tipo de sitemap revisado: urlset
- Puntaje: 100
- Recomendacion: incluir

## Sitemaps
- https://www.panamaamerica.com.pa/sitemap_google_news.xml
- https://www.panamaamerica.com.pa/rss/recent/index.xml

## Patrones de articulos
- /aldea-global/{slug-or-article}
- /politica/{slug-or-article}
- /provincias/{slug-or-article}
- /sociedad/{slug-or-article}
- /sucesos/{slug-or-article}

## Secciones validas observadas
- aldea-global
- politica
- provincias
- sociedad
- sucesos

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
- https://www.panamaamerica.com.pa/provincias/unachi-aplica-tijerazo-sobresueldos-y-gastos-de-representacion-por-crisis-de-34-millones
- https://www.panamaamerica.com.pa/sucesos/hallan-muerto-hector-sambrano-representante-de-barrio-colon-y-procesado-por-los-auxilios
- https://www.panamaamerica.com.pa/aldea-global/plantas-de-interior-las-mejores-especies-para-purificar-el-aire-1263527
- https://www.panamaamerica.com.pa/sociedad/expresidente-ricardo-martinelli-presenta-rocco-su-nuevo-amigo-canino-1263526
- https://www.panamaamerica.com.pa/politica/mulino-y-fujimori-buscaran-reimpulsar-el-tlc-entre-panama-y-peru-la-presidenta-es-invitada
- https://www.panamaamerica.com.pa/sociedad/el-secreto-esta-en-tu-cocina-superalimentos-economicos-y-cotidianos-que-deberias-comer
- https://www.panamaamerica.com.pa/politica/retencion-de-buques-cual-es-la-aspiracion-de-panama-en-su-proxima-reunion-con-los-chinos
- https://www.panamaamerica.com.pa/sociedad/tu-higado-ya-hace-el-trabajo-lo-que-nadie-te-cuenta-sobre-los-riesgos-ocultos-de-las-dietas

## Limites de crawling propuestos
- Maximo 10 a 25 URLs por fuente durante demo.
- DOWNLOAD_DELAY >= 1.0s.
- User-agent identificable: `PanamaNewsSemestralBot/0.1 (+academic source audit; contact: local-demo)`.
- Timeouts y retries limitados.
- Cache local opcional para pruebas repetidas.

## Riesgos de fragilidad
- No observado.

## Notas
- evidencia de sitemaps guardada en data/audit/sitemap_samples/panama_america_sitemap_samples.json
