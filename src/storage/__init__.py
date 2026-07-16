"""Persistencia externa de corridas del pipeline."""

from src.storage.snowflake import SnowflakeConfig, SnowflakeRepository

__all__ = ["SnowflakeConfig", "SnowflakeRepository"]
