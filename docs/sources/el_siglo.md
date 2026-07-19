# El Siglo

- Base URL: https://elsiglo.com.pa
- robots.txt: https://elsiglo.com.pa/robots.txt
- Estado robots: 200
- Permitido por robots para user-agent academico: si
- Sitemaps encontrados: 3
- Sitemap elegido: https://elsiglo.com.pa/sitemapforgoogle.xml
- Tipo de sitemap revisado: urlset
- Puntaje: 100
- Recomendacion: incluir
- Seleccion final para spiders: no
- Justificacion de seleccion: Reserva tecnica o exclusion para esta implementacion.
- Estabilidad HTML observada: alta (100% de muestras con respuesta util)
- Calidad de contenido observada: alta

## Sitemaps
- https://elsiglo.com.pa/sitemap.xml
- https://elsiglo.com.pa/sitemapforgoogle.xml
- https://elsiglo.com.pa/megasitemap.xml

## Patrones de articulos
- /opinion/{slug-or-article}
- /panama/{slug-or-article}

## Secciones validas observadas
- opinion
- panama

## Secciones excluidas
- autor
- tag
- tema
- login
- rss
- secciones sin patron de articulo

## Campos extraibles
- canonical_url
- text
- title

## Metadatos estructurados inspeccionados
- JSON-LD
- Open Graph
- canonical URL
- meta description
- schema.org NewsArticle/Article

## Muestras de articulos
- https://elsiglo.com.pa/opinion/columnas/oscar-wilde-la-solidaridad-la-verdadera-riqueza-GB24074013
- https://elsiglo.com.pa/opinion/columnas/la-corrupcion-y-las-agendas-gubernamentales-FB24073886
- https://elsiglo.com.pa/opinion/columnas/observaciones-de-la-cidh-a-panama-en-materia-de-derechos-humanos-KB24073845
- https://elsiglo.com.pa/opinion/infidencias-y-confidencias/infidencias-y-confidencias-del-14-de-julio-de-2026-KB24073823
- https://elsiglo.com.pa/panama/nacionales/hasta-bachilleratos-brujos-crece-el-escandalo-en-el-meduca-PB24074218
- https://elsiglo.com.pa/opinion/caricaturas/caricatura-del-14-de-julio-de-2026-OB24078170
- https://elsiglo.com.pa/edicion-impresa/portada-del-impreso-del-14-de-julio-de-2026-CO24083230
- https://elsiglo.com.pa/farandula/senorita-blg-2026-se-inspira-en-tambores-de-africa-BO24083345

## Limites de crawling propuestos
- Maximo 10 a 25 URLs por fuente durante demo.
- DOWNLOAD_DELAY >= 1.0s.
- User-agent identificable: `PanamaNewsSemestralBot/0.1 (+academic source audit; contact: local-demo)`.
- Timeouts y retries limitados.
- Cache local opcional para pruebas repetidas.

## Riesgos de fragilidad
- No observado.

## Notas
- evidencia de sitemaps guardada en data/audit/sitemap_samples/el_siglo_sitemap_samples.json
