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
- Seleccion final para spiders: no
- Justificacion de seleccion: Incluida por cobertura social, sucesos y provincias, que amplia el contraste tematico.
- Estabilidad HTML observada: alta (100% de muestras con respuesta util)
- Calidad de contenido observada: alta

## Sitemaps
- https://www.panamaamerica.com.pa/sitemap_google_news.xml
- https://www.panamaamerica.com.pa/rss/recent/index.xml

## Patrones de articulos
- /deportes/{slug-or-article}
- /economia/{slug-or-article}
- /mundo/{slug-or-article}

## Secciones validas observadas
- deportes
- economia
- mundo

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
- https://www.panamaamerica.com.pa/deportes/tuchel-se-hace-responsable-de-la-derrota-1264062
- https://www.panamaamerica.com.pa/deportes/seran-siempre-argentinas-jugadores-defienden-bandera-de-malvinas-tras-ganar-ingleses
- https://www.panamaamerica.com.pa/economia/la-paradoja-de-panama-la-economia-crece-en-el-papel-pero-la-crisis-laboral-y-la-venta-de
- https://www.panamaamerica.com.pa/deportes/messi-una-vez-mas-hemos-demostrado-que-nadie-nos-regala-nada-1264060
- https://www.panamaamerica.com.pa/mundo/el-momento-de-invertir-en-panama-es-ahora-no-despues-senalo-mulino-en-mexico-1264059
- https://www.panamaamerica.com.pa/deportes/lautaro-martinez-siempre-sone-con-hacer-este-gol-1264058
- https://www.panamaamerica.com.pa/deportes/el-nacional-u23-inicia-con-todo-1264057
- https://www.panamaamerica.com.pa/deportes/dona-perfecta-lidera-matricula-para-la-segunda-gema-de-la-triple-corona-1264056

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
