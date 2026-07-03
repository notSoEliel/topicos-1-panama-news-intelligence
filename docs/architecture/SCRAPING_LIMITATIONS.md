# Deficiencias y Riesgos del Scraping

Este archivo resume riesgos tecnicos especificos. La lectura ampliada esta en [limitaciones de defensa](../defense/limitations_and_risks.md) y [flujo de scraping](../pipeline/scraping_flow.md).

## Estado actual

La ingesta ya no es un scraper generico de portada: cada fuente aprobada tiene sitemap auditado, secciones validas, patrones de URL y perfil de selectores. Scrapy respeta `robots.txt`, limita requests, usa user-agent identificable y no usa RSS como fallback.

## Deficiencias conocidas

- **Telemetro:** usa sitemap index comprimido por mes. El spider limita sitemaps anidados recientes, pero puede extraer articulos no exactamente del dia si el sitemap index cambia de orden.
- **La Prensa:** buena estructura Arc Publishing y metadatos, pero algunas secciones como `vivir` pueden introducir contenido menos alineado con monitoreo politico/social.
- **Panama America:** sitemap Google News es util, pero mezcla sociedad, aldea global y sucesos. Requiere filtros tematicos si se quiere un tablero mas institucional.
- **Mi Diario:** aporta policiales y nacionales, pero puede sesgar riesgo hacia sucesos. Conviene limitar policiales o balancear con otras fuentes si el objetivo es monitoreo ejecutivo amplio.
- **Metro Libre:** URLs con sufijos tipo codigo son estables, pero hay deportes/internacionales que pueden bajar relevancia para alertas locales.

## Mejoras recomendadas

- Guardar fixtures HTML por fuente para pruebas de extracción sin red.
- Medir tasa de campos vacios por fuente: titulo, fecha, autor, texto, imagen y canonical.
- Agregar filtros por cobertura esperada, no solo seccion URL.
- Crear spiders separados por clase cuando una fuente necesite logica propia mas compleja.
- Registrar en el trace cuantas URLs fueron descartadas por patron, seccion o bajo `word_count`.
