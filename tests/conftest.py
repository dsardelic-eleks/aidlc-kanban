import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def api_client(tmp_path):
    application = create_app(tmp_path / "test-kanban.sqlite3", seed_data=False)
    with TestClient(application) as client:
        yield client
