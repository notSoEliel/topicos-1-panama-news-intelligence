# Etapa vigente: arquitectura híbrida con Snowflake

La aplicación continúa siendo local: Scrapy obtiene noticias, Groq es el proveedor principal de análisis, Ollama el fallback local y TF-IDF/KMeans produce los clusters. Snowflake es el repositorio analítico y no ejecuta scraping ni IA.

## Configuración

1. Copia `.env.example` a `.env`.
2. Completa `SNOWFLAKE_ACCOUNT`, `SNOWFLAKE_USER`, `SNOWFLAKE_WAREHOUSE` y `SNOWFLAKE_DATABASE`. En esta cuenta, el identificador confirmado para el conector es `am56580.mexico-central.azure`, el usuario `ELIEL`, el warehouse `TE1_WH` y la base de trabajo aprobada es `SNOWFLAKE_LEARNING_DB` (la base `USER$ELIEL` es personal y no admite creación de tablas).
3. Deja `SNOWFLAKE_AUTHENTICATOR=externalbrowser`; el primer acceso abrirá el navegador para autenticación.
4. Ejecuta `uv sync` y luego `uv run python scripts/snowflake_healthcheck.py`.

El warehouse recomendado para esta etapa es `X-SMALL` con auto-suspend de 60 segundos. El script crea el esquema `PANAMA_NEWS`, el registro de publicaciones y las tablas del paquete estrella sin borrar datos existentes. Para evitar múltiples ventanas de autenticación, la cuenta debe tener `ALLOW_ID_TOKEN = TRUE`; se puede revisar con `SHOW PARAMETERS LIKE 'ALLOW_ID_TOKEN' IN ACCOUNT`.

Si el healthcheck devuelve `390190 ... SAML Identity Provider account parameter`, el problema está en la autenticación externa de la cuenta, no en el modelo ni en el warehouse. En ese caso se debe reautenticar la cuenta desde Snowflake o elegir otro método permitido por la cuenta. El adaptador también admite `SNOWFLAKE_AUTHENTICATOR=snowflake` con `SNOWFLAKE_PASSWORD` únicamente en el `.env` local; nunca se debe guardar una contraseña, token o clave privada en el repositorio.

## Publicación

Desde Streamlit se ejecuta una corrida live, se revisan los gates y se pulsa **Publicar snapshot Power BI**. La aplicación archiva la corrida en `data/runs/<pipeline_run_id>/`, genera el mismo contrato de tablas documentado para Power BI y lo carga en Snowflake. Repetir el mismo `run_id` reemplaza esa corrida y no duplica sus hechos.

La implementación llama `commit()` y `rollback()`, pero todavía no fuerza
`autocommit=False` en el conector. Por eso la publicación debe considerarse
idempotente por corrida, no una transacción multi-tabla atómica verificada.

El modo `demo/offline` es solo una herramienta local explícita: no es el valor predeterminado, no se archiva como corrida publicable y `publish_run`/`publish_run_to_snowflake` lo rechazan. Las salidas de `data/powerbi/` (`CSV`, `manifest.json` y `panama_news_powerbi.xlsx`) representan siempre el último paquete generado; el workbook queda como respaldo reproducible, mientras Snowflake es el origen principal del modelo publicado.

La separación de persistencia queda así:

```text
Pipeline live validado
  ├─ data/runs/<run_id>/          evidencia local inmutable de la corrida
  ├─ data/powerbi/*.csv           último paquete local reproducible
  ├─ data/powerbi/*.xlsx          respaldo para importación por archivo
  └─ Snowflake.PANAMA_NEWS        historial, snapshot actual y auditoría publicada
```

## Power BI

En Power BI se usa el conector Snowflake en modo Import para `SNOWFLAKE_DATABASE.PANAMA_NEWS`. El modelo canónico documenta relaciones, medidas DAX y seis páginas objetivo. El informe web anterior conserva aliases históricos hasta completar su migración visual. Las páginas ejecutivas deben filtrar `DimRun[is_latest_published] = TRUE()`.

La rama no despliega Streamlit dentro de Snowflake y no migra los modelos de IA. Eso queda fuera de la etapa 1.
