# Modos de Demo

Fecha de referencia: 18 de julio de 2026.

## Modo demo/offline

El modo live es el comportamiento predeterminado. El modo demo/offline debe activarse explícitamente y no puede publicarse ni entrar al historial de corridas.

Carga `data/demo/noticias_demo.csv`. Es util para defensa sin depender de red, sitios externos o claves LLM. La UI y el trace indican explicitamente que esta activo.

## Modo live scraping

Ejecuta Scrapy sobre fuentes aprobadas. Usa robots.txt, sitemaps auditados, patrones URL, selectores por fuente y limites de crawling.

## Diferencia importante

El dataset local no es fallback automatico del scraping vivo. Si live scraping falla, el usuario debe revisar trace y decidir si cambia a modo demo/offline.
