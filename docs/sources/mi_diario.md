# Mi Diario

- Base URL: https://www.midiario.com
- robots.txt: https://www.midiario.com/robots.txt
- Estado robots: 200
- Permitido por robots para user-agent academico: si
- Sitemaps encontrados: 2
- Sitemap elegido: https://www.midiario.com/arc/outboundfeeds/news-sitemap/?outputType=xml
- Tipo de sitemap revisado: urlset
- Puntaje: 95
- Recomendacion: incluir
- Seleccion final para spiders: si
- Justificacion de seleccion: Incluida por cobertura policial y nacional, valiosa para alertas y monitoreo ejecutivo.
- Estabilidad HTML observada: alta (100% de muestras con respuesta util)
- Calidad de contenido observada: alta

## Sitemaps
- https://www.midiario.com/arc/outboundfeeds/sitemap?outputType=xml
- https://www.midiario.com/arc/outboundfeeds/news-sitemap/?outputType=xml

## Patrones de articulos
- /deportivas/{slug-or-article}
- /farandula/{slug-or-article}

## Secciones validas observadas
- deportivas
- farandula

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
- https://www.midiario.com/deportivas/curry-intensifica-el-reclutamiento-de-lebron-james-en-los-warriors/
- https://www.midiario.com/deportivas/tuchel-no-se-arrepiente-tras-caer-ante-argentina/
- https://www.midiario.com/deportivas/francia-busca-renacer-tras-el-adios-de-deschamps/
- https://www.midiario.com/deportivas/estados-unidos-analiza-el-futuro-de-pochettino/
- https://www.midiario.com/farandula/ocho-anos-tras-las-rejas-anyuri-rompe-el-silencio-tras-condena-por-robo-en-su-residencia/
- https://www.midiario.com/deportivas/los-tres-leones-pa-la-casa-argentina-gana-2-1-y-entran-en-la-final-del-mundial/
- https://www.midiario.com/loterias/sorteo-miercolito-del-15-de-julio-del-2026/
- https://www.midiario.com/deportivas/panama-dejo-de-sobrevivir-y-construyo-una-identidad-propia/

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
