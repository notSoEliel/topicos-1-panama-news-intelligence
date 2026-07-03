# Mi Diario

- Base URL: https://www.midiario.com
- robots.txt: https://www.midiario.com/robots.txt
- Estado robots: 200
- Permitido por robots para user-agent academico: si
- Sitemaps encontrados: 2
- Sitemap elegido: https://www.midiario.com/arc/outboundfeeds/news-sitemap/?outputType=xml
- Tipo de sitemap revisado: urlset
- Puntaje: 100
- Recomendacion: incluir

## Sitemaps
- https://www.midiario.com/arc/outboundfeeds/sitemap?outputType=xml
- https://www.midiario.com/arc/outboundfeeds/news-sitemap/?outputType=xml

## Patrones de articulos
- /loterias/{slug-or-article}
- /nacionales/{slug-or-article}
- /policiales/{slug-or-article}

## Secciones validas observadas
- loterias
- nacionales
- policiales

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
- https://www.midiario.com/nacionales/quien-era-hector-sambrano-el-representante-que-cubrio-las-vacaciones-de-nando-menes-en-el-ifarhu/
- https://www.midiario.com/policiales/ultima-hora-hallan-sin-vida-al-representante-de-barrio-colon-hector-zambrano-en-un-apartamento-de-la-capital/
- https://www.midiario.com/loterias/gordito-del-zodiaco-del-3-de-julio-de-2026/
- https://www.midiario.com/nacionales/solo-habra-700-cupos-minsa-realizara-feria-de-carnes-este-domingo/
- https://www.midiario.com/nacionales/mulino-habla-de-soberania-del-canal-en-fiesta-de-independencia-de-eeuu/
- https://www.midiario.com/policiales/video-robo-en-local-de-buhoneria-en-terminal-de-puerto-armuelles-deja-dos-aprehendidos/
- https://www.midiario.com/nacionales/quieres-cambiar-tu-vida-inadeh-lanza-preinscripcion-de-cursos-y-asi-puedes-aplicar/
- https://www.midiario.com/farandula/saludos-a-mi-suegra-jossie-jimenez-vacila-al-futbolista-fulo-martinez-y-las-redes-estallan/

## Limites de crawling propuestos
- Maximo 10 a 25 URLs por fuente durante demo.
- DOWNLOAD_DELAY >= 1.0s.
- User-agent identificable: `PanamaNewsSemestralBot/0.1 (+academic source audit; contact: local-demo)`.
- Timeouts y retries limitados.
- Cache local opcional para pruebas repetidas.

## Riesgos de fragilidad
- sitemap no descargable: https://www.midiario.com/arc/outboundfeeds/sitemap?outputType=xml

## Notas
- evidencia de sitemaps guardada en data/audit/sitemap_samples/mi_diario_sitemap_samples.json
