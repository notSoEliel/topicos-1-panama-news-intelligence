# Metro Libre

- Base URL: https://www.metrolibre.com
- robots.txt: https://www.metrolibre.com/robots.txt
- Estado robots: 200
- Permitido por robots para user-agent academico: si
- Sitemaps encontrados: 3
- Sitemap elegido: https://www.metrolibre.com/sitemapforgoogle.xml
- Tipo de sitemap revisado: urlset
- Puntaje: 100
- Recomendacion: incluir
- Seleccion final para spiders: si
- Justificacion de seleccion: Incluida por cobertura nacional, politica y economica, con buena estabilidad observada.
- Estabilidad HTML observada: alta (100% de muestras con respuesta util)
- Calidad de contenido observada: alta

## Sitemaps
- https://www.metrolibre.com/sitemap.xml
- https://www.metrolibre.com/sitemapforgoogle.xml
- https://www.metrolibre.com/megasitemap.xml

## Patrones de articulos
- /internacionales/{slug-or-article}
- /la-esquinita/{slug-or-article}
- /opinion/{slug-or-article}

## Secciones validas observadas
- internacionales
- la-esquinita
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
- text
- title

## Metadatos estructurados inspeccionados
- JSON-LD
- Open Graph
- canonical URL
- meta description
- schema.org NewsArticle/Article

## Muestras de articulos
- https://www.metrolibre.com/internacionales/macron-anuncia-un-minuto-de-silencio-antes-del-francia-espana-por-el-10-aniversario-del-ataque-de-niza-IO24082028
- https://www.metrolibre.com/internacionales/las-llamas-siguen-avanzando-en-el-bosque-de-fontainebleau-cerca-de-paris-AO24082064
- https://www.metrolibre.com/internacionales/hasta-lo-ultimo-el-trauma-de-un-voluntario-por-encontrar-a-sus-familiares-sepultados-en-venezuela-BO24082102
- https://www.metrolibre.com/la-esquinita/la-esquinita-del-14-de-julio-de-2026-KB24077397
- https://www.metrolibre.com/opinion/tejemeneje/tejemeneje-del-14-de-julio-de-2026-KB24075078
- https://www.metrolibre.com/cultura/pretty-woman-un-romance-hecho-musical-PB24076669
- https://www.metrolibre.com/politica/debate-por-descuentos-y-contratacion-de-familiares-AB24072046
- https://www.metrolibre.com/opinion/editorial/editorial-las-tiendas-del-pueblo-de-ima-IB24074387

## Limites de crawling propuestos
- Maximo 10 a 25 URLs por fuente durante demo.
- DOWNLOAD_DELAY >= 1.0s.
- User-agent identificable: `PanamaNewsSemestralBot/0.1 (+academic source audit; contact: local-demo)`.
- Timeouts y retries limitados.
- Cache local opcional para pruebas repetidas.

## Riesgos de fragilidad
- No observado.

## Notas
- evidencia de sitemaps guardada en data/audit/sitemap_samples/metro_libre_sitemap_samples.json
