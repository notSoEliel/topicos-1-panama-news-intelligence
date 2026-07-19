"""Publicación del modelo estrella en Snowflake.

La aplicación sigue ejecutando scraping y análisis localmente. Este módulo solo
publica el paquete validado y deja el historial listo para Power BI.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd
from dotenv import load_dotenv
from src.storage.schema import table_schema


TABLES = (
    "DimDate", "DimSource", "DimCategory", "DimSentiment", "DimCriticality",
    "DimAlertPriority", "DimCluster", "DimAnalysisMethod", "DimRun",
    "FactNews", "FactNewsHistory", "FactSourceRun", "MLModelMetrics", "SnapshotInfo", "LLMInsights", "InsightEvidence",
)
STATIC_TABLES = set(TABLES) - {"DimRun", "FactNews", "FactSourceRun", "MLModelMetrics", "SnapshotInfo", "LLMInsights"}
# Estas tablas llegan completas en cada paquete: incluyen el historial local o
# representan el snapshot actual completo, por lo que deben reemplazarse juntas.
REPLACE_TABLES = STATIC_TABLES | {"DimRun", "FactNews", "FactNewsHistory", "FactSourceRun"}


@dataclass(frozen=True)
class SnowflakeConfig:
    account: str
    user: str
    warehouse: str
    database: str
    schema: str = "PANAMA_NEWS"
    role: str | None = None
    authenticator: str = "externalbrowser"
    password: str | None = None

    @classmethod
    def from_env(cls) -> "SnowflakeConfig":
        load_dotenv()
        env_values = {name: os.getenv(name, "").strip() for name in ("SNOWFLAKE_ACCOUNT", "SNOWFLAKE_USER", "SNOWFLAKE_WAREHOUSE", "SNOWFLAKE_DATABASE")}
        missing = [name for name, value in env_values.items() if not value]
        if missing:
            raise ValueError(f"Faltan variables Snowflake: {', '.join(missing)}")
        return cls(
            account=env_values["SNOWFLAKE_ACCOUNT"],
            user=env_values["SNOWFLAKE_USER"],
            warehouse=env_values["SNOWFLAKE_WAREHOUSE"],
            database=env_values["SNOWFLAKE_DATABASE"],
            schema=os.getenv("SNOWFLAKE_SCHEMA", "PANAMA_NEWS").strip() or "PANAMA_NEWS",
            role=os.getenv("SNOWFLAKE_ROLE", "").strip() or None,
            authenticator=os.getenv("SNOWFLAKE_AUTHENTICATOR", "externalbrowser").strip() or "externalbrowser",
            password=os.getenv("SNOWFLAKE_PASSWORD", "").strip() or None,
        )

    def connect_kwargs(self) -> dict[str, str]:
        values = {
            "account": self.account, "user": self.user, "warehouse": self.warehouse,
            "database": self.database, "schema": self.schema, "authenticator": self.authenticator,
        }
        if self.role:
            values["role"] = self.role
        if self.authenticator.lower() == "snowflake":
            if not self.password:
                raise ValueError("SNOWFLAKE_PASSWORD es obligatorio cuando SNOWFLAKE_AUTHENTICATOR=snowflake")
            values["password"] = self.password
        return values


class SnowflakeRepository:
    """Repositorio pequeño y explícito para publicar una corrida completa."""

    def __init__(self, config: SnowflakeConfig | None = None, connection: Any | None = None):
        self.config = config or SnowflakeConfig.from_env()
        self._connection = connection

    def connect(self) -> Any:
        if self._connection is None:
            try:
                import snowflake.connector
            except ImportError as exc:  # pragma: no cover - depende del entorno
                raise RuntimeError("Instala snowflake-connector-python para publicar en Snowflake.") from exc
            self._connection = snowflake.connector.connect(**self.config.connect_kwargs())
        return self._connection

    def healthcheck(self) -> dict[str, Any]:
        connection = self.connect()
        cursor = connection.cursor()
        try:
            cursor.execute("SELECT CURRENT_ACCOUNT(), CURRENT_USER(), CURRENT_WAREHOUSE(), CURRENT_DATABASE(), CURRENT_SCHEMA()")
            row = cursor.fetchone()
            return {"account": row[0], "user": row[1], "warehouse": row[2], "database": row[3], "schema": row[4]}
        finally:
            cursor.close()

    def ensure_schema(self) -> None:
        """Crea base, esquema, tablas y vistas sin destruir datos."""
        connection = self.connect()
        cursor = connection.cursor()
        try:
            cursor.execute(f"CREATE SCHEMA IF NOT EXISTS {self._ident(self.config.schema)}")
            cursor.execute(f"USE SCHEMA {self._ident(self.config.schema)}")
            cursor.execute("CREATE TABLE IF NOT EXISTS _PUBLISH_LOG (PIPELINE_RUN_ID VARCHAR PRIMARY KEY, PUBLISHED_AT TIMESTAMP_TZ, ROW_COUNT NUMBER, STATUS VARCHAR)")
            cursor.execute("CREATE TABLE IF NOT EXISTS _TABLE_COLUMNS (TABLE_NAME VARCHAR, COLUMN_NAME VARCHAR, DATA_TYPE VARCHAR, PRIMARY KEY (TABLE_NAME, COLUMN_NAME))")
            connection.commit()
        finally:
            cursor.close()

    def publish_directory(self, output_dir: str | Path, run_id: str) -> dict[str, Any]:
        """Publica los CSV canónicos del paquete, reemplazando solo la misma corrida.

        Las dimensiones se reconstruyen completas desde el paquete; las tablas de
        hechos y evidencia son idempotentes por ``pipeline_run_id``.
        """
        directory = Path(output_dir)
        frames = {name: pd.read_csv(directory / f"{name}.csv") for name in TABLES if (directory / f"{name}.csv").exists()}
        missing = sorted(set(TABLES) - set(frames))
        if missing:
            raise ValueError(f"Paquete Snowflake incompleto; faltan: {', '.join(missing)}")
        self.ensure_schema()
        connection = self.connect()
        try:
            cursor = connection.cursor()
            cursor.execute(f"USE SCHEMA {self._ident(self.config.schema)}")
            for name, frame in frames.items():
                self._ensure_table(cursor, name, frame)
                run_scoped = any(str(column).lower() == "pipeline_run_id" for column in frame.columns)
                if name in REPLACE_TABLES or not run_scoped:
                    cursor.execute(f"TRUNCATE TABLE {self._ident(name)}")
                else:
                    cursor.execute(f"DELETE FROM {self._ident(name)} WHERE PIPELINE_RUN_ID = %s", (run_id,))
                self._write_frame(connection, name, frame)
            cursor.execute("UPDATE DIMRUN SET IS_LATEST_PUBLISHED = FALSE WHERE PIPELINE_RUN_ID <> %s", (run_id,))
            cursor.execute("UPDATE DIMRUN SET IS_LATEST_PUBLISHED = TRUE WHERE PIPELINE_RUN_ID = %s", (run_id,))
            cursor.execute("MERGE INTO _PUBLISH_LOG target USING (SELECT %s AS PIPELINE_RUN_ID, CURRENT_TIMESTAMP() AS PUBLISHED_AT, %s AS ROW_COUNT, 'published' AS STATUS) source ON target.PIPELINE_RUN_ID = source.PIPELINE_RUN_ID WHEN MATCHED THEN UPDATE SET PUBLISHED_AT = source.PUBLISHED_AT, ROW_COUNT = source.ROW_COUNT, STATUS = source.STATUS WHEN NOT MATCHED THEN INSERT (PIPELINE_RUN_ID, PUBLISHED_AT, ROW_COUNT, STATUS) VALUES (source.PIPELINE_RUN_ID, source.PUBLISHED_AT, source.ROW_COUNT, source.STATUS)", (run_id, len(frames["FactNews"])))
            connection.commit()
            return {"run_id": run_id, "database": self.config.database, "schema": self.config.schema, "warehouse": self.config.warehouse, "tables": {name: len(frame) for name, frame in frames.items()}, "status": "published"}
        except Exception:
            connection.rollback()
            raise
        finally:
            cursor.close()

    def _ensure_table(self, cursor: Any, name: str, frame: pd.DataFrame) -> None:
        schema = table_schema(name, list(frame.columns))
        columns = ", ".join(f"{self._ident(column)} {schema[column]}" for column in frame.columns)
        cursor.execute(f"CREATE TABLE IF NOT EXISTS {self._ident(name)} ({columns})")
        cursor.execute(f"DESC TABLE {self._ident(name)}")
        existing_rows = cursor.fetchall()
        existing = {str(row[0]).upper(): str(row[1]).upper() for row in existing_rows}
        for column, expected in schema.items():
            if column.upper() in existing and expected not in existing[column.upper()]:
                raise ValueError(f"Drift de tipo Snowflake en {name}.{column}: {existing[column.upper()]} != {expected}; ejecuta la migración controlada")
        for column, series in frame.items():
            if str(column).upper() not in existing:
                cursor.execute(f"ALTER TABLE {self._ident(name)} ADD COLUMN {self._ident(column)} {schema[column]}")

    def _write_frame(self, connection: Any, name: str, frame: pd.DataFrame) -> None:
        if frame.empty:
            return
        try:
            from snowflake.connector.pandas_tools import write_pandas
        except ImportError as exc:  # pragma: no cover
            raise RuntimeError("La instalación de Snowflake requiere el extra pandas.") from exc
        schema = table_schema(name, list(frame.columns))
        clean = frame.copy()
        for column, snowflake_type in schema.items():
            if column not in clean:
                continue
            if snowflake_type == "TIMESTAMP_TZ":
                clean[column] = pd.to_datetime(clean[column], errors="coerce", utc=True)
            elif snowflake_type == "DATE":
                clean[column] = pd.to_datetime(clean[column], errors="coerce").dt.date
            elif snowflake_type in {"NUMBER", "FLOAT"}:
                clean[column] = pd.to_numeric(clean[column], errors="coerce")
            elif snowflake_type == "BOOLEAN":
                clean[column] = clean[column].map(lambda value: value if isinstance(value, bool) else str(value).strip().lower() in {"true", "1", "yes", "si", "sí"})
        clean = clean.where(pd.notna(clean), None)
        # Las tablas se crean con identificadores Snowflake no entrecomillados
        # (mayúsculas). Desactivar el quoting evita buscar columnas lowercase
        # distintas a las que creó _ensure_table.
        ok, _, _, _ = write_pandas(connection, clean, name.upper(), schema=self.config.schema.upper(), quote_identifiers=False, auto_create_table=False, use_logical_type=True)
        if not ok:
            raise RuntimeError(f"Snowflake rechazó la carga de {name}.")

    @staticmethod
    def _snowflake_type(series: pd.Series) -> str:
        if pd.api.types.is_bool_dtype(series):
            return "BOOLEAN"
        if pd.api.types.is_integer_dtype(series):
            return "NUMBER"
        if pd.api.types.is_float_dtype(series):
            return "FLOAT"
        return "VARCHAR"

    @staticmethod
    def _ident(value: str) -> str:
        if not value.replace("_", "").isalnum():
            raise ValueError(f"Identificador Snowflake inválido: {value}")
        return value.upper()
