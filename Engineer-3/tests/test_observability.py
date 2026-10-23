import re

TRACE_ID = re.compile(r"[0-9a-f]{32}")


def test_every_response_has_a_trace_id(client):
    response = client.get("/health")
    assert TRACE_ID.fullmatch(response.headers["x-trace-id"])


def test_trace_ids_are_unique_per_request(client):
    ids = {client.get("/health").headers["x-trace-id"] for _ in range(3)}
    assert len(ids) == 3


def test_trace_id_is_present_on_error_responses(client):
    assert client.get("/auth/me").headers["x-trace-id"]  # 401
    assert client.post("/auth/register", json={}).headers["x-trace-id"]  # 422
    assert client.get("/nope").headers["x-trace-id"]  # 404


def test_request_log_contains_expected_fields(client, json_logs):
    response = client.get("/health")
    lines = [
        line
        for line in json_logs()
        if line.get("event") == "request_completed" and line["path"] == "/health"
    ]
    assert lines
    line = lines[-1]
    assert line["method"] == "GET"
    assert line["status_code"] == 200
    assert line["duration_ms"] >= 0
    assert line["trace_id"] == response.headers["x-trace-id"]
    assert line["level"] == "INFO"


def test_failed_requests_log_their_status_code(client, auth_headers, json_logs):
    unauthorized = client.get("/auth/me")
    missing = client.get("/applications/9999", headers=auth_headers)

    by_trace = {
        line["trace_id"]: line
        for line in json_logs()
        if line.get("event") == "request_completed"
    }
    assert by_trace[unauthorized.headers["x-trace-id"]]["status_code"] == 401
    assert by_trace[missing.headers["x-trace-id"]]["status_code"] == 404


def test_status_change_log_shares_trace_id_with_request_log(
    client, auth_headers, make_application, json_logs
):
    application = make_application()
    response = client.patch(
        f"/applications/{application['id']}",
        json={"status": "Interview"},
        headers=auth_headers,
    )
    trace_id = response.headers["x-trace-id"]

    events = {
        line["event"]: line
        for line in json_logs()
        if line["trace_id"] == trace_id and "event" in line
    }
    assert {"status_changed", "request_completed"} <= events.keys()
    changed = events["status_changed"]
    assert changed["application_id"] == application["id"]
    assert changed["old_status"] == "Applied"
    assert changed["new_status"] == "Interview"
    assert events["request_completed"]["path"] == f"/applications/{application['id']}"


def test_rejected_status_change_is_not_logged_as_changed(
    client, auth_headers, make_application, json_logs
):
    application = make_application()
    client.patch(
        f"/applications/{application['id']}",
        json={"status": "Offer"},
        headers=auth_headers,
    )
    assert not [line for line in json_logs() if line.get("event") == "status_changed"]


def test_logs_are_valid_json_with_core_keys(client, json_logs):
    client.get("/health")
    for line in json_logs():
        assert {"timestamp", "level", "logger", "message", "trace_id"} <= line.keys()
