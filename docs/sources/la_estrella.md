# La Estrella de Panama

- Base URL: https://www.laestrella.com.pa
- robots.txt: https://www.laestrella.com.pa/robots.txt
- Estado robots: 200
- Permitido por robots para user-agent academico: si
- Sitemaps encontrados: 3
- Sitemap elegido: https://www.laestrella.com.pa/sitemapforgoogle.xml
- Tipo de sitemap revisado: urlset
- Puntaje: 100
- Recomendacion: incluir
- Seleccion final para spiders: no
- Justificacion de seleccion: Reserva tecnica o exclusion para esta implementacion.
- Estabilidad HTML observada: alta (100% de muestras con respuesta util)
- Calidad de contenido observada: alta

## Sitemaps
- https://www.laestrella.com.pa/sitemap.xml
- https://www.laestrella.com.pa/sitemapforgoogle.xml
- https://www.laestrella.com.pa/megasitemap.xml

## Patrones de articulos
- /opinion/{slug-or-article}
- /vida-y-cultura/{slug-or-article}

## Secciones validas observadas
- opinion
- vida-y-cultura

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
- https://www.laestrella.com.pa/vida-y-cultura/eventos/talenpro-2026-estos-son-los-finalistas-que-competiran-en-la-gran-gala-nacional-KO24080903
- https://www.laestrella.com.pa/opinion/editorial/que-la-corrupcion-no-quede-impune-KB24078354
- https://www.laestrella.com.pa/opinion/columnistas/el-costo-de-la-desercion-escolar-en-panama-PB24078241
- https://www.laestrella.com.pa/opinion/columnistas/autoridades-universitarias-elegidas-capacidad-de-respuesta-y-pruebas-de-acreditacion-medica-LB24078289
- https://www.laestrella.com.pa/opinion/columnistas/panama-no-deberia-tener-pobres-GB24078853
- https://www.laestrella.com.pa/opinion/columnistas/la-geografia-y-la-mineria-en-panama-BB24078889
- https://www.laestrella.com.pa/opinion/columnistas/el-mapa-de-la-verdad-decidir-el-futuro-con-la-ley-y-la-ciencia-EB24079085
- https://www.laestrella.com.pa/opinion/la-llorona/la-llorona-del-14-de-julio-de-2026-JB24079246

## Limites de crawling propuestos
- Maximo 10 a 25 URLs por fuente durante demo.
- DOWNLOAD_DELAY >= 1.0s.
- User-agent identificable: `PanamaNewsSemestralBot/0.1 (+academic source audit; contact: local-demo)`.
- Timeouts y retries limitados.
- Cache local opcional para pruebas repetidas.

## Riesgos de fragilidad
- No observado.

## Notas
- evidencia de sitemaps guardada en data/audit/sitemap_samples/la_estrella_sitemap_samples.json
