"""离线验证配置、连接凭证处理及健康检查失败行为。"""

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from sqlalchemy.exc import OperationalError

from app.config import DatabaseConfigurationError, load_database_settings
from app.database import get_engine
from app.main import database_health, health


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.project_root = Path(directory.name)
        settings = {
            "DB_HOST": "localhost",
            "DB_PORT": "5432",
            "DB_NAME": "test_database",
            "DB_USER": "test_user",
            "DB_PASSWORD": "test-secret@/#:$",
        }
        env_patch = patch.dict(os.environ, settings, clear=True)
        env_patch.start()
        self.addCleanup(env_patch.stop)
        root_patch = patch("app.config.PROJECT_ROOT", self.project_root)
        root_patch.start()
        self.addCleanup(root_patch.stop)
        get_engine.cache_clear()
        self.addCleanup(get_engine.cache_clear)

    def test_missing_password_is_rejected_without_exposing_secrets(self):
        os.environ["DB_PASSWORD"] = ""
        with self.assertRaises(DatabaseConfigurationError) as raised:
            load_database_settings()
        self.assertIn("DB_PASSWORD", str(raised.exception))
        self.assertNotIn("test-secret", str(raised.exception))

    def test_invalid_ports_are_rejected(self):
        for value in ("abc", "0", "65536"):
            with self.subTest(port=value):
                os.environ["DB_PORT"] = value
                with self.assertRaises(DatabaseConfigurationError):
                    load_database_settings()

    def test_environment_overrides_dotenv(self):
        (self.project_root / ".env").write_text("DB_HOST=file-host\n", encoding="utf-8")
        self.assertEqual(load_database_settings().host, "localhost")

    def test_special_password_survives_dotenv_and_engine_url(self):
        password = os.environ.pop("DB_PASSWORD")
        (self.project_root / ".env").write_text(
            f"DB_PASSWORD='{password}'\n", encoding="utf-8"
        )
        settings = load_database_settings()
        self.assertNotIn(password, repr(settings))
        engine = get_engine()
        self.addCleanup(engine.dispose)
        self.assertEqual(engine.url.password, password)
        self.assertNotIn(password, str(engine.url))

    def test_health_does_not_require_database(self):
        os.environ["DB_PASSWORD"] = ""
        self.assertEqual(health(), {"status": "ok"})
        self.assertEqual(database_health().status_code, 503)

    def test_connection_failure_is_sanitized(self):
        error = OperationalError("secret SQL", {}, Exception("secret credential"))
        with patch("app.main.check_database", side_effect=error):
            response = database_health()
        self.assertEqual(response.status_code, 503)
        self.assertEqual(
            json.loads(response.body),
            {"status": "error", "detail": "数据库连接失败"},
        )


if __name__ == "__main__":
    unittest.main()
