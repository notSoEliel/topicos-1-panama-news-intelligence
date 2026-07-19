import os
import unittest
from unittest.mock import patch

from src.storage.snowflake import SnowflakeConfig, SnowflakeRepository


class SnowflakeStorageTest(unittest.TestCase):
    def test_config_maps_environment_names(self):
        values = {
            "SNOWFLAKE_ACCOUNT": "org-account",
            "SNOWFLAKE_USER": "ELIEL",
            "SNOWFLAKE_WAREHOUSE": "TE1_WH",
            "SNOWFLAKE_DATABASE": "ANALYTICS",
            "SNOWFLAKE_SCHEMA": "PANAMA_NEWS",
            "SNOWFLAKE_AUTHENTICATOR": "snowflake",
            "SNOWFLAKE_PASSWORD": "local-only",
        }
        with patch.dict(os.environ, values, clear=True):
            config = SnowflakeConfig.from_env()
        self.assertEqual(config.account, "org-account")
        self.assertEqual(config.database, "ANALYTICS")
        self.assertEqual(config.connect_kwargs()["password"], "local-only")

    def test_native_auth_requires_local_password(self):
        config = SnowflakeConfig("account", "user", "warehouse", "database", authenticator="snowflake")
        with self.assertRaisesRegex(ValueError, "SNOWFLAKE_PASSWORD"):
            config.connect_kwargs()

    def test_identifiers_are_restricted(self):
        self.assertEqual(SnowflakeRepository._ident("DimRun"), "DIMRUN")
        with self.assertRaises(ValueError):
            SnowflakeRepository._ident("schema.table")

