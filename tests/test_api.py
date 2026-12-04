from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


def valid_unit_request(**overrides):
    request = {
        "title": "Summarize a customer's recent orders",
        "type": "Feature",
        "assignee": "Priya",
        "initialStage": "Intent Capture",
    }
    request.update(overrides)
    return request


def test_create_unit_returns_generated_id_and_contract_fields(api_client):
    response = api_client.post(
        "/api/units",
        json=valid_unit_request(),
    )

    assert response.status_code == 201
    unit = response.json()
    UUID(unit["id"])
    assert unit == {
        "id": unit["id"],
        "title": "Summarize a customer's recent orders",
        "type": "Feature",
        "assignee": "Priya",
        "currentStage": "Intent Capture",
        "approvalStatus": "Normal",
    }
    assert response.headers["location"] == f"/api/units/{unit['id']}"


def test_health_endpoint_reports_application_readiness(api_client):
    response = api_client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_application_startup_seeds_twelve_units(tmp_path):
    application = create_app(tmp_path / "seeded-app.sqlite3")

    with TestClient(application) as client:
        response = client.get("/api/units")

    assert response.status_code == 200
    assert len(response.json()) == 12


def test_create_and_delete_state_survive_application_restarts(tmp_path):
    database_path = tmp_path / "restart.sqlite3"
    first_app = create_app(database_path, seed_data=False)
    with TestClient(first_app) as first_client:
        created = first_client.post(
            "/api/units",
            json=valid_unit_request(),
        ).json()

    second_app = create_app(database_path, seed_data=False)
    with TestClient(second_app) as second_client:
        assert second_client.get(f"/api/units/{created['id']}").status_code == 200
        assert second_client.delete(f"/api/units/{created['id']}").status_code == 204

    restarted_app = create_app(database_path, seed_data=False)
    with TestClient(restarted_app) as restarted_client:
        assert restarted_client.get(f"/api/units/{created['id']}").status_code == 404


def test_list_and_get_units_return_persisted_contract_data(api_client):
    created = api_client.post(
        "/api/units",
        json=valid_unit_request(),
    ).json()

    listed = api_client.get("/api/units")
    retrieved = api_client.get(f"/api/units/{created['id']}")

    assert listed.status_code == 200
    assert listed.json() == [created]
    assert retrieved.status_code == 200
    assert retrieved.json() == created


def test_delete_unit_returns_no_content_and_removes_the_record(api_client):
    created = api_client.post(
        "/api/units",
        json=valid_unit_request(),
    ).json()

    deleted = api_client.delete(f"/api/units/{created['id']}")

    assert deleted.status_code == 204
    assert deleted.content == b""
    assert api_client.get(f"/api/units/{created['id']}").status_code == 404


@pytest.mark.parametrize(
    "overrides",
    [
        {"title": "   "},
        {"type": "Epic"},
        {"assignee": "Taylor"},
        {"initialStage": "Unknown Stage"},
        {"type": "Bug", "initialStage": "Intent Capture"},
    ],
)
def test_invalid_create_input_returns_422_without_persisting(overrides, api_client):
    response = api_client.post(
        "/api/units",
        json=valid_unit_request(**overrides),
    )

    assert response.status_code == 422
    assert response.json()["code"] in {"VALIDATION_FAILED", "INVALID_VALUE"}
    assert api_client.get("/api/units").json() == []


def test_unknown_request_fields_are_ignored(api_client):
    response = api_client.post(
        "/api/units",
        json=valid_unit_request(unplannedField="compatible addition"),
    )

    assert response.status_code == 201
    assert "unplannedField" not in response.json()


def test_missing_unit_returns_404(api_client):
    response = api_client.get("/api/units/not-present")

    assert response.status_code == 404
    assert response.json()["code"] == "NOT_FOUND"


def test_failed_create_returns_conflict_and_does_not_report_success(api_client):
    with api_client.app.state.database.transaction() as connection:
        connection.execute(
            """
            CREATE TRIGGER reject_api_unit_insert
            BEFORE INSERT ON work_units
            BEGIN
                SELECT RAISE(ABORT, 'simulated failed write');
            END
            """
        )

    response = api_client.post("/api/units", json=valid_unit_request())

    assert response.status_code == 409
    assert response.json()["code"] == "CONSTRAINT_VIOLATION"
    assert api_client.get("/api/units").json() == []


def test_unavailable_sqlite_store_returns_503_for_reads_and_writes(api_client, tmp_path):
    api_client.app.state.database.path = str(
        tmp_path / "missing-parent" / "unavailable.sqlite3"
    )

    read_response = api_client.get("/api/units")
    write_response = api_client.post(
        "/api/units",
        json=valid_unit_request(),
    )

    assert read_response.status_code == 503
    assert write_response.status_code == 503
    assert read_response.json()["code"] == "STORE_UNAVAILABLE"
