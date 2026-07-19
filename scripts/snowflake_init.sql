-- Referencia reproducible. La aplicación ejecuta CREATE IF NOT EXISTS y conserva el historial.
-- Configura SNOWFLAKE_DATABASE y SNOWFLAKE_SCHEMA en .env antes de ejecutar el healthcheck.
CREATE SCHEMA IF NOT EXISTS PANAMA_NEWS;
USE SCHEMA PANAMA_NEWS;
-- Las tablas se crean con los tipos inferidos del paquete CSV para mantenerse alineadas
-- con src/powerbi/export.py y no duplicar el contrato del modelo estrella.
