"""Automated unit and integration tests for the Cloud DevOps Pipeline API."""

from fastapi.testclient import TestClient

from app import __version__
from app.main import app

client = TestClient(app)


def test_root_endpoint():
    """Verify root endpoint returns service overview and navigation links."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["service"] == "cloud-devops-pipeline"
    assert data["version"] == __version__
    assert data["health"] == "/health"


def test_health_check_endpoint():
    """Verify /health probe returns 200 OK and expected schema."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["version"] == __version__
    assert "uptime_seconds" in data
    assert data["uptime_seconds"] >= 0


def test_cloud_run_info_endpoint(monkeypatch):
    """Verify /api/v1/info reads Cloud Run environment variables accurately."""
    monkeypatch.setenv("K_SERVICE", "cloud-devops-api")
    monkeypatch.setenv("K_REVISION", "cloud-devops-api-00012-xyz")
    monkeypatch.setenv("GCP_REGION", "europe-west1")

    response = client.get("/api/v1/info")
    assert response.status_code == 200
    data = response.json()
    assert data["service"] == "cloud-devops-api"
    assert data["revision"] == "cloud-devops-api-00012-xyz"
    assert data["region"] == "europe-west1"


def test_list_items():
    """Verify listing deployment items returns initial seeded records."""
    response = client.get("/api/v1/items")
    assert response.status_code == 200
    items = response.json()
    assert isinstance(items, list)
    assert len(items) >= 2


def test_create_get_and_delete_item():
    """Verify full lifecycle of creating, retrieving, and deleting an item."""
    payload = {
        "name": "Canary Rollout v2.0",
        "description": "Testing automated deployment pipeline",
        "environment": "staging",
        "priority": 2,
    }
    create_resp = client.post("/api/v1/items", json=payload)
    assert create_resp.status_code == 201
    created = create_resp.json()
    item_id = created["id"]
    assert created["name"] == payload["name"]
    assert created["environment"] == "staging"

    # Retrieve created item
    get_resp = client.get(f"/api/v1/items/{item_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["id"] == item_id

    # Delete created item
    del_resp = client.delete(f"/api/v1/items/{item_id}")
    assert del_resp.status_code == 204

    # Confirm 404 after deletion
    missing_resp = client.get(f"/api/v1/items/{item_id}")
    assert missing_resp.status_code == 404


def test_get_and_delete_nonexistent_item_returns_404():
    """Verify requesting or deleting an unknown item ID returns 404 Not Found."""
    get_resp = client.get("/api/v1/items/99999")
    assert get_resp.status_code == 404
    assert "not found" in get_resp.json()["detail"].lower()

    del_resp = client.delete("/api/v1/items/99999")
    assert del_resp.status_code == 404
    assert "not found" in del_resp.json()["detail"].lower()


def test_create_item_validation_error():
    """Verify invalid payload triggers 422 Unprocessable Entity."""
    invalid_payload = {
        "name": "",  # Empty name violates min_length=1
        "priority": 10,  # Violates le=5
    }
    response = client.post("/api/v1/items", json=invalid_payload)
    assert response.status_code == 422
