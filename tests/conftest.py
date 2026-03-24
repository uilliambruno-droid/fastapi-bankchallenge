import os
import sys
from importlib import import_module, reload
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parents[1]
TEST_DATABASE_PATH = PROJECT_ROOT / "test_bank.db"
TEST_DATABASE_URL = f"sqlite+aiosqlite:///{TEST_DATABASE_PATH}"

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

os.environ["APP_ENV"] = "test"
os.environ["DATABASE_URL"] = TEST_DATABASE_URL
os.environ["JWT_SECRET_KEY"] = "test-secret-key-with-at-least-32-characters"


def _run_migrations(sync_database_url: str) -> None:
    alembic_cfg = Config(str(PROJECT_ROOT / "alembic.ini"))
    alembic_cfg.set_main_option("script_location", str(PROJECT_ROOT / "migrations"))
    alembic_cfg.set_main_option("sqlalchemy.url", sync_database_url)
    command.upgrade(alembic_cfg, "head")


def _reload_app_modules() -> None:
    modules_to_reset = [
        "src.main",
        "src.controllers.auth",
        "src.controllers.transaction",
        "src.dependencies",
        "src.services.account",
        "src.services.transaction",
        "src.database",
        "src.config",
    ]
    for module_name in modules_to_reset:
        if module_name in sys.modules:
            del sys.modules[module_name]


@pytest.fixture
def client() -> TestClient:
    _reload_app_modules()
    if TEST_DATABASE_PATH.exists():
        TEST_DATABASE_PATH.unlink()

    config_module = import_module("src.config")
    config_module = reload(config_module)
    settings = config_module.settings

    _run_migrations(settings.database_url.replace("+aiosqlite", ""))

    app_module = import_module("src.main")
    app_module = reload(app_module)
    app = app_module.app

    with TestClient(app) as test_client:
        yield test_client

    if TEST_DATABASE_PATH.exists():
        TEST_DATABASE_PATH.unlink()
