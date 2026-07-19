"""Comprueba la sesión Snowflake configurada mediante login del navegador."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dotenv import load_dotenv

from src.storage.snowflake import SnowflakeRepository


if __name__ == "__main__":
    load_dotenv()
    try:
        repository = SnowflakeRepository()
        repository.ensure_schema()
        print(json.dumps(repository.healthcheck(), ensure_ascii=False, indent=2))
    except Exception as exc:
        raise SystemExit(f"Snowflake no está configurado o no pudo autenticarse: {exc}") from exc
