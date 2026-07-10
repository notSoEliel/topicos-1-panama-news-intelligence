# Catalogo de KPIs

| KPI | Definicion | Uso | Limite interpretativo |
|---|---|---|---|
| Total Noticias | Suma de `article_count` | Volumen del snapshot | No representa todo el universo de noticias |
| Fuentes Activas | Medios con al menos un articulo | Cobertura disponible | Depende de sitemap, filtros y limite de crawling |
| Riesgo Promedio | Media de `risk_score` | Priorizar monitoreo | No es probabilidad de un evento |
| Noticias Criticas | Articulos con criticidad alta | Alertas ejecutivas | Depende del analisis LLM o heuristico |
| Noticias Alto Riesgo | `risk_score >= 65` | Priorizacion adicional | Umbral operativo, no clinico ni oficial |
| Tasa Sentimiento Negativo | Noticias negativas / total | Tono de cobertura | No demuestra impacto de opinion publica |
| Cobertura Potencialmente Similar | Noticias con similitud coseno >= 0.72 | Detectar repeticion o cobertura compartida | No confirma que dos medios copiaron la noticia |
| Clusters Activos | Clusters con noticias en el snapshot | Agenda tematica | Depende de TF-IDF y del dataset disponible |
| Completitud de Extraccion | Promedio de titulo, fecha, canonical, descripcion y texto presentes | Calidad del scraping | Un campo presente no garantiza que su contenido sea perfecto |

No se incluyen KPIs de audiencia, viralidad, alcance, precision o exactitud del LLM porque esas variables no provienen del scraping actual y no hay etiquetas de referencia.
