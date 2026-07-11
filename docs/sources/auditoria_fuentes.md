# Auditoria de Fuentes Panamenas

Fecha de auditoria: 2026-07-03T15:59:24

Esta auditoria guarda evidencia local antes de implementar spiders. La recomendacion no es ciega: combina puntaje tecnico con cobertura tematica y riesgos de demo.

## Seleccion final justificada
- **Telemetro** (100/100): aporta actualidad general, nacionales e internacionales, con sitemaps noticiosos claros y metadatos estructurados.
- **La Prensa** (100/100): aporta politica, judiciales, sociedad y cobertura institucional; es fuerte para monitoreo ejecutivo.
- **Panama America** (100/100): aporta politica, sociedad, provincias y sucesos, con sitemap Google News directo.
- **Mi Diario** (100/100): aporta nacionales y policiales, util para riesgo y alertas, con sitemap news de Arc Publishing.
- **Metro Libre** (100/100): aporta nacionales, economia, deportes y cobertura urbana; mejora diversidad frente a fuentes mas politicas.

**Reservas:** El Siglo queda como fuente tecnicamente viable pero no seleccionada en la primera version para evitar sesgar el tablero hacia cronica roja. TVN y En Segundos quedan en reserva porque requieren una seleccion mas fina de sitemap reciente antes de convertirlos en spiders de demo.

## Puntajes

| Medio | Puntaje | Recomendacion | Sitemap elegido | Muestras | Riesgos |
|---|---:|---|---|---:|---|
| Telemetro | 100 | incluir | https://www.telemetro.com/sitemap/news-full/sitemap-index.xml | 8 | bajo |
| La Prensa | 100 | incluir | https://www.prensa.com/arc/outboundfeeds/news-sitemap/?outputType=xml | 8 | bajo |
| Panama America | 100 | incluir | https://www.panamaamerica.com.pa/sitemap_google_news.xml | 8 | bajo |
| Mi Diario | 100 | incluir | https://www.midiario.com/arc/outboundfeeds/news-sitemap/?outputType=xml | 8 | sitemap no descargable: https://www.midiario.com/arc/outboundfeeds/sitemap?outputType=xml |
| Metro Libre | 100 | incluir | https://www.metrolibre.com/sitemapforgoogle.xml | 8 | bajo |
| El Siglo | 100 | reserva tecnica | https://elsiglo.com.pa/sitemapforgoogle.xml | 8 | cobertura mas concentrada en cronica roja |
| TVN | 93 | reserva tecnica | https://www.tvn-2.com/tvn_sitemap_contents_2008_12.xml | 8 | sitemap reciente requiere seleccion mas fina |
| En Segundos | 93 | reserva tecnica | https://ensegundos.com.pa/sitemap-pt-post-2016-10.xml | 8 | sitemap no descargable: https://ensegundos.com.pa/wp-sitemap.xml |
| La Estrella de Panama | 20 | excluir | - | 0 | robots.txt no disponible o no legible |

## Regla de no scraping agresivo
- Maximo 10 a 25 URLs por fuente durante demo.
- Delays razonables entre requests.
- User-agent identificable: `PanamaNewsSemestralBot/0.1 (+academic source audit; contact: local-demo)`.
- Timeouts y retries limitados.
- Cache local opcional para evitar repetir requests durante pruebas.
