# Auditoria de Fuentes Panamenas

Fecha de auditoria: 2026-07-15T23:12:16

Esta auditoria guarda evidencia local antes de implementar spiders. La recomendacion no es ciega: combina puntaje tecnico con cobertura tematica y riesgos de demo.

## Recomendacion final para implementacion
La viabilidad tecnica se evalua con puntaje; la selección final agrega cobertura tematica, diversidad editorial y conveniencia para el alcance del proyecto.
- **Panama America** (100/100): Incluida por cobertura social, sucesos y provincias, que amplia el contraste tematico.
- **Metro Libre** (100/100): Incluida por cobertura nacional, politica y economica, con buena estabilidad observada.
- **Telemetro** (99/100): Incluida por cobertura nacional y actualidad, metadatos estructurados y un sitemap de noticias util.
- **Mi Diario** (95/100): Incluida por cobertura policial y nacional, valiosa para alertas y monitoreo ejecutivo.
- **La Prensa** (93/100): Incluida por cobertura politica, judicial y economica, con estructura editorial consistente.

## Puntajes

| Medio | Puntaje | Recomendacion | Sitemap elegido | Muestras | HTML | Contenido | Riesgos |
|---|---:|---|---|---:|---|---|---|
| Panama America | 100 | incluir | https://www.panamaamerica.com.pa/sitemap_google_news.xml | 8 | alta | alta | bajo |
| Metro Libre | 100 | incluir | https://www.metrolibre.com/sitemapforgoogle.xml | 8 | alta | alta | bajo |
| El Siglo | 100 | incluir | https://elsiglo.com.pa/sitemapforgoogle.xml | 8 | alta | alta | bajo |
| La Estrella de Panama | 100 | incluir | https://www.laestrella.com.pa/sitemapforgoogle.xml | 8 | alta | alta | bajo |
| Telemetro | 99 | incluir | https://www.telemetro.com/sitemap-news.xml | 8 | alta | media | bajo |
| Mi Diario | 95 | incluir | https://www.midiario.com/arc/outboundfeeds/news-sitemap/?outputType=xml | 8 | alta | alta | sitemap no descargable: https://www.midiario.com/arc/outboundfeeds/sitemap?outputType=xml |
| La Prensa | 93 | incluir | https://www.prensa.com/arc/outboundfeeds/news-sitemap/?outputType=xml | 8 | alta | alta | bajo |
| TVN | 91 | incluir | https://www.tvn-2.com/tvn_sitemap_contents_2008_12.xml | 8 | alta | baja | bajo |
| En Segundos | 88 | incluir | https://ensegundos.com.pa/sitemap-pt-post-2016-10.xml | 8 | alta | alta | sitemap no descargable: https://ensegundos.com.pa/wp-sitemap.xml |

## Regla de no scraping agresivo
- Maximo 10 a 25 URLs por fuente durante demo.
- Delays razonables entre requests.
- User-agent identificable: `PanamaNewsSemestralBot/0.1 (+academic source audit; contact: local-demo)`.
- Timeouts y retries limitados.
- Cache local opcional para evitar repetir requests durante pruebas.
