from pathlib import Path
import os

TEST_DB = Path("test_progressive_delivery.db")
if TEST_DB.exists():
    TEST_DB.unlink()
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB}"

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
AUTH = {"Authorization": "Bearer release-demo-token"}
VIEWER = {"Authorization": "Bearer viewer-demo-token"}


def create_release():
    response = client.post(
        "/api/v1/releases",
        headers=AUTH,
        json={
            "service_name": "checkout-api",
            "namespace": "payments",
            "version": "2.4.0",
            "previous_version": "2.3.7",
            "strategy": "canary",
            "max_error_rate": 0.02,
            "max_p95_latency_ms": 350,
            "min_success_rate": 0.98,
        },
    )
    assert response.status_code == 200, response.text
    return response.json()


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_viewer_cannot_create_release():
    response = client.post(
        "/api/v1/releases",
        headers=VIEWER,
        json={"service_name": "catalog-api", "version": "1.0.0"},
    )
    assert response.status_code == 403


def test_canary_advance_and_passing_analysis():
    release = create_release()
    advanced = client.post(f"/api/v1/releases/{release['id']}/advance", headers=AUTH)
    assert advanced.status_code == 200
    assert advanced.json()["current_weight"] == 5
    analysis = client.post(
        f"/api/v1/releases/{release['id']}/analyze",
        headers=AUTH,
        json={"success_rate": 0.995, "error_rate": 0.005, "p95_latency_ms": 210, "saturation": 0.45},
    )
    assert analysis.status_code == 200
    assert analysis.json()["recommendation"] == "ADVANCE"


def test_failed_analysis_triggers_automatic_rollback():
    release = create_release()
    client.post(f"/api/v1/releases/{release['id']}/advance", headers=AUTH)
    analysis = client.post(
        f"/api/v1/releases/{release['id']}/analyze",
        headers=AUTH,
        json={"success_rate": 0.90, "error_rate": 0.10, "p95_latency_ms": 900, "saturation": 0.95},
    )
    assert analysis.status_code == 200
    assert analysis.json()["recommendation"] == "ROLLBACK"
    current = client.get(f"/api/v1/releases/{release['id']}", headers=AUTH)
    assert current.json()["status"] == "ROLLED_BACK"
    assert current.json()["current_weight"] == 0


def test_chaos_experiment_lifecycle():
    release = create_release()
    created = client.post(
        "/api/v1/chaos/experiments",
        headers=AUTH,
        json={"release_id": release["id"], "name": "checkout pod-delete validation", "experiment_type": "pod-delete", "target": "deployment/checkout-api", "duration_seconds": 30},
    )
    assert created.status_code == 200
    experiment_id = created.json()["id"]
    started = client.post(f"/api/v1/chaos/experiments/{experiment_id}/start", headers=AUTH)
    assert started.json()["status"] == "RUNNING"
    completed = client.post(f"/api/v1/chaos/experiments/{experiment_id}/complete", headers=AUTH, json={"result": "PASSED", "notes": "Workload recovered within the expected window"})
    assert completed.json()["status"] == "COMPLETED"
    assert completed.json()["result"] == "PASSED"


def test_dashboard_and_metrics():
    dashboard = client.get("/api/v1/dashboard/summary", headers=AUTH)
    assert dashboard.status_code == 200
    assert "releases" in dashboard.json()
    metrics = client.get("/metrics")
    assert metrics.status_code == 200
    assert "progressive_delivery_events_total" in metrics.text
