def create_unit(client, **overrides):
    request = {
        "title": "Lifecycle test unit",
        "type": "Feature",
        "assignee": "Alex",
        "initialStage": "Intent Capture",
    }
    request.update(overrides)
    return client.post("/api/units", json=request).json()


def test_board_returns_lifecycle_phases_and_units(api_client):
    response = api_client.get("/api/board")

    assert response.status_code == 200
    board = response.json()
    assert [phase["name"] for phase in board["phases"]] == [
        "Inception",
        "Construction",
        "Operations",
    ]
    assert board["phases"][0]["stages"] == [
        "Intent Capture",
        "Scope Definition",
        "Requirements Analysis",
        "Domain Design",
        "Units Generation",
        "Contract Design",
    ]
    assert board["units"] == []


def test_feature_gate_move_approval_and_history(api_client):
    unit = create_unit(api_client)

    moved = api_client.post(
        f"/api/units/{unit['id']}/transitions",
        json={"toStage": "Scope Definition"},
    )
    assert moved.status_code == 200
    assert moved.json()["approvalStatus"] == "Awaiting Approval"

    approved = api_client.post(
        f"/api/units/{unit['id']}/approvals",
        json={"decision": "Approve"},
    )
    assert approved.status_code == 200
    assert approved.json()["currentStage"] == "Requirements Analysis"
    assert approved.json()["approvalStatus"] == "Approved"

    history = api_client.get(f"/api/units/{unit['id']}/history")
    assert history.status_code == 200
    assert [entry["type"] for entry in history.json()["entries"]] == [
        "Move",
        "Approve",
    ]


def test_bug_shortened_workflow_happy_path(api_client):
    unit = create_unit(
        api_client,
        type="Bug",
        initialStage="Scope Definition",
    )

    moved = api_client.post(
        f"/api/units/{unit['id']}/transitions",
        json={"toStage": "Domain Design"},
    )
    assert moved.status_code == 200
    assert moved.json()["approvalStatus"] == "Awaiting Approval"

    approved = api_client.post(
        f"/api/units/{unit['id']}/approvals",
        json={"decision": "Approve"},
    )
    assert approved.status_code == 200
    assert approved.json()["currentStage"] == "Code Generation"


def test_pending_gate_blocks_forward_and_backward_moves(api_client):
    unit = create_unit(api_client)
    api_client.post(
        f"/api/units/{unit['id']}/transitions",
        json={"toStage": "Scope Definition"},
    )

    response = api_client.post(
        f"/api/units/{unit['id']}/transitions",
        json={"toStage": "Requirements Analysis"},
    )

    assert response.status_code == 409
    assert api_client.get(f"/api/units/{unit['id']}").json()["currentStage"] == (
        "Scope Definition"
    )


def test_reject_requires_feedback_and_records_change_request(api_client):
    unit = create_unit(api_client)
    api_client.post(
        f"/api/units/{unit['id']}/transitions",
        json={"toStage": "Scope Definition"},
    )

    missing_feedback = api_client.post(
        f"/api/units/{unit['id']}/approvals",
        json={"decision": "Reject"},
    )
    assert missing_feedback.status_code == 422

    rejected = api_client.post(
        f"/api/units/{unit['id']}/approvals",
        json={"decision": "Reject", "feedback": "Clarify the scope."},
    )
    assert rejected.status_code == 200
    assert rejected.json()["approvalStatus"] == "Changes Requested"
    assert rejected.json()["currentStage"] == "Scope Definition"

    history = api_client.get(f"/api/units/{unit['id']}/history").json()
    entries = history["entries"]
    assert entries[-1]["type"] == "Reject"
    assert entries[-1]["feedback"] == "Clarify the scope."

    blocked = api_client.post(
        f"/api/units/{unit['id']}/transitions",
        json={"toStage": "Requirements Analysis"},
    )
    assert blocked.status_code == 409


def test_invalid_transition_stage_and_non_pending_approval(api_client):
    unit = create_unit(api_client)

    invalid_stage = api_client.post(
        f"/api/units/{unit['id']}/transitions",
        json={"toStage": "Unknown Stage"},
    )
    assert invalid_stage.status_code == 422

    disallowed = api_client.post(
        f"/api/units/{unit['id']}/transitions",
        json={"toStage": "Domain Design"},
    )
    assert disallowed.status_code == 409

    not_pending = api_client.post(
        f"/api/units/{unit['id']}/approvals",
        json={"decision": "Approve"},
    )
    assert not_pending.status_code == 409


def test_lifecycle_operations_return_404(api_client):
    for method, path, body in (
        ("post", "/api/units/missing/transitions", {"toStage": "Scope Definition"}),
        ("post", "/api/units/missing/approvals", {"decision": "Approve"}),
        ("get", "/api/units/missing/history", None),
    ):
        response = getattr(api_client, method)(path, json=body) if body else (
            getattr(api_client, method)(path)
        )
        assert response.status_code == 404
        assert response.json()["code"] == "NOT_FOUND"


def test_approval_write_is_atomic_when_history_insert_fails(api_client):
    unit = create_unit(api_client)
    api_client.post(
        f"/api/units/{unit['id']}/transitions",
        json={"toStage": "Scope Definition"},
    )

    with api_client.app.state.database.transaction() as connection:
        connection.execute(
            """
            CREATE TRIGGER reject_history_insert
            BEFORE INSERT ON transition_history
            BEGIN
                SELECT RAISE(ABORT, 'simulated history failure');
            END
            """
        )

    response = api_client.post(
        f"/api/units/{unit['id']}/approvals",
        json={"decision": "Approve"},
    )

    assert response.status_code == 409
    unchanged = api_client.get(f"/api/units/{unit['id']}").json()
    assert unchanged["currentStage"] == "Scope Definition"
    assert unchanged["approvalStatus"] == "Awaiting Approval"
    assert [
        entry["type"]
        for entry in api_client.get(
            f"/api/units/{unit['id']}/history"
        ).json()["entries"]
    ] == ["Move"]


def test_unavailable_store_returns_503_for_lifecycle_operations(api_client, tmp_path):
    unit = create_unit(api_client)
    api_client.app.state.database.path = str(
        tmp_path / "missing-parent" / "unavailable.sqlite3"
    )

    transition = api_client.post(
        f"/api/units/{unit['id']}/transitions",
        json={"toStage": "Scope Definition"},
    )
    history = api_client.get(f"/api/units/{unit['id']}/history")

    assert transition.status_code == 503
    assert history.status_code == 503
