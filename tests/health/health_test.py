from fastapi.testclient import TestClient
from src.db.connection import get_session
from src.main import app


def test_health_check_success(client: TestClient):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "connected"}


def test_health_check_database_unavailable():
    class FailingSession:
        def exec(self, *_args, **_kwargs):
            raise RuntimeError("Database connection failed")

    def override_failing_session():
        yield FailingSession()

    app.dependency_overrides[get_session] = override_failing_session
    try:
        client = TestClient(app)
        response = client.get("/api/health")
        assert response.status_code == 503
        assert response.json() == {
            "detail": {"status": "unavailable", "database": "disconnected"}
        }
    finally:
        app.dependency_overrides.clear()
