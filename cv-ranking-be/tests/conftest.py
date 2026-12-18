from __future__ import annotations

import sys
from pathlib import Path

import pytest

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

TEST_SECRET_KEY = "test-secret-key-that-is-long-enough-1234"


@pytest.fixture()
def fresh_app(tmp_path, monkeypatch):
    """Import the app against a throwaway SQLite file. Returns a loader so tests can change env first."""
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'test.db'}")
    monkeypatch.setenv("SECRET_KEY", TEST_SECRET_KEY)
    monkeypatch.setenv("OPENAI_API_KEY", "")  # empty wins over a local .env value

    def load():
        for name in [module for module in sys.modules if module == "app" or module.startswith("app.")]:
            del sys.modules[name]
        from app.main import app

        return app

    return load


@pytest.fixture()
def client(fresh_app):
    from fastapi.testclient import TestClient

    with TestClient(fresh_app()) as test_client:
        yield test_client


@pytest.fixture()
def anyio_backend():
    return "asyncio"
