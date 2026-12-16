import pytest


def patch_status(client, headers, application_id, status):
    return client.patch(
        f"/applications/{application_id}", json={"status": status}, headers=headers
    )


# ---------- create / read ----------


def test_create_application_defaults(make_application, company):
    application = make_application()
    assert application["status"] == "Applied"
    assert application["company"]["id"] == company["id"]
    assert application["status_changed_at"]
    assert application["created_at"]


def test_create_with_unknown_company(client, auth_headers):
    response = client.post(
        "/applications", json={"company_id": 9999, "role": "Dev"}, headers=auth_headers
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Company not found"


def test_create_with_invalid_status(client, auth_headers, company):
    response = client.post(
        "/applications",
        json={"company_id": company["id"], "role": "Dev", "status": "Hired"},
        headers=auth_headers,
    )
    assert response.status_code == 422


@pytest.mark.parametrize(
    "payload", [{"role": "Dev"}, {"company_id": 1}, {"company_id": 1, "role": ""}]
)
def test_create_validation_errors(client, auth_headers, payload):
    response = client.post("/applications", json=payload, headers=auth_headers)
    assert response.status_code == 422


def test_get_application(client, auth_headers, make_application):
    application = make_application()
    response = client.get(f"/applications/{application['id']}", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["id"] == application["id"]


def test_get_missing_application(client, auth_headers):
    response = client.get("/applications/9999", headers=auth_headers)
    assert response.status_code == 404
    assert response.json()["detail"] == "Application not found"


def test_applications_require_auth(client):
    assert client.get("/applications").status_code == 401
    assert client.post("/applications", json={}).status_code == 401
    assert client.get("/applications/1").status_code == 401


# ---------- pagination, filtering, search ----------


def test_pagination(client, auth_headers, make_application):
    for i in range(5):
        make_application(role=f"Role {i}")

    first = client.get("/applications?limit=2", headers=auth_headers).json()
    assert len(first["items"]) == 2
    assert first["total"] == 5
    assert first["skip"] == 0 and first["limit"] == 2

    last = client.get("/applications?skip=4&limit=2", headers=auth_headers).json()
    assert len(last["items"]) == 1
    assert last["total"] == 5

    beyond = client.get("/applications?skip=10", headers=auth_headers).json()
    assert beyond["items"] == []
    assert beyond["total"] == 5


def test_pagination_pages_do_not_overlap(client, auth_headers, make_application):
    for i in range(4):
        make_application(role=f"Role {i}")
    page1 = client.get("/applications?limit=2", headers=auth_headers).json()["items"]
    page2 = client.get("/applications?skip=2&limit=2", headers=auth_headers).json()[
        "items"
    ]
    ids = [a["id"] for a in page1 + page2]
    assert len(ids) == len(set(ids)) == 4


@pytest.mark.parametrize("query", ["skip=-1", "limit=0", "limit=101"])
def test_pagination_bounds(client, auth_headers, query):
    assert client.get(f"/applications?{query}", headers=auth_headers).status_code == 422


def test_filter_by_status(client, auth_headers, make_application):
    first = make_application(role="One")
    make_application(role="Two")
    patch_status(client, auth_headers, first["id"], "Interview")

    interview = client.get(
        "/applications?status=Interview", headers=auth_headers
    ).json()
    assert interview["total"] == 1
    assert interview["items"][0]["id"] == first["id"]

    applied = client.get("/applications?status=Applied", headers=auth_headers).json()
    assert applied["total"] == 1


def test_filter_by_invalid_status(client, auth_headers):
    assert (
        client.get("/applications?status=Hired", headers=auth_headers).status_code
        == 422
    )


def test_filter_by_company(client, auth_headers, company, make_application):
    other = client.post(
        "/companies", json={"name": "Globex"}, headers=auth_headers
    ).json()
    make_application(role="At Acme")
    make_application(company_id=other["id"], role="At Globex")

    result = client.get(
        f"/applications?company_id={other['id']}", headers=auth_headers
    ).json()
    assert result["total"] == 1
    assert result["items"][0]["role"] == "At Globex"


def test_search_by_role_is_case_insensitive(client, auth_headers, make_application):
    make_application(role="Backend Engineer")
    make_application(role="Frontend Developer")

    result = client.get("/applications?q=ENGINEER", headers=auth_headers).json()
    assert result["total"] == 1
    assert result["items"][0]["role"] == "Backend Engineer"
    assert (
        client.get("/applications?q=nothing", headers=auth_headers).json()["total"] == 0
    )


def test_filters_combine(client, auth_headers, make_application):
    one = make_application(role="Backend Engineer")
    make_application(role="Backend Developer")
    patch_status(client, auth_headers, one["id"], "Interview")

    result = client.get(
        "/applications?status=Interview&q=backend", headers=auth_headers
    ).json()
    assert result["total"] == 1


# ---------- update ----------


def test_update_fields(client, auth_headers, make_application):
    application = make_application()
    response = client.patch(
        f"/applications/{application['id']}",
        json={
            "role": "Staff Engineer",
            "job_url": "https://jobs.example/1",
            "notes": "hi",
        },
        headers=auth_headers,
    )
    assert response.status_code == 200
    body = response.json()
    assert body["role"] == "Staff Engineer"
    assert body["job_url"] == "https://jobs.example/1"
    assert body["notes"] == "hi"


def test_update_company(client, auth_headers, make_application):
    other = client.post(
        "/companies", json={"name": "Globex"}, headers=auth_headers
    ).json()
    application = make_application()
    response = client.patch(
        f"/applications/{application['id']}",
        json={"company_id": other["id"]},
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["company"]["name"] == "Globex"


def test_update_to_unknown_company(client, auth_headers, make_application):
    application = make_application()
    response = client.patch(
        f"/applications/{application['id']}",
        json={"company_id": 9999},
        headers=auth_headers,
    )
    assert response.status_code == 404


def test_update_missing_application(client, auth_headers):
    response = client.patch(
        "/applications/9999", json={"role": "X"}, headers=auth_headers
    )
    assert response.status_code == 404


def test_update_can_clear_job_url(client, auth_headers, make_application):
    application = make_application(job_url="https://jobs.example/1")
    response = client.patch(
        f"/applications/{application['id']}",
        json={"job_url": None},
        headers=auth_headers,
    )
    assert response.json()["job_url"] is None


# ---------- status transitions ----------


def test_status_change_updates_timestamp(client, auth_headers, make_application):
    application = make_application()
    response = patch_status(client, auth_headers, application["id"], "Interview")
    assert response.status_code == 200
    assert response.json()["status"] == "Interview"
    assert response.json()["status_changed_at"] != application["status_changed_at"]


def test_non_status_update_keeps_status_timestamp(
    client, auth_headers, make_application
):
    application = make_application()
    response = client.patch(
        f"/applications/{application['id']}", json={"notes": "x"}, headers=auth_headers
    )
    assert response.json()["status_changed_at"] == application["status_changed_at"]


def test_same_status_is_a_no_op(client, auth_headers, make_application):
    application = make_application()
    response = patch_status(client, auth_headers, application["id"], "Applied")
    assert response.status_code == 200
    assert response.json()["status_changed_at"] == application["status_changed_at"]


@pytest.mark.parametrize(
    "path",
    [
        ["Interview"],
        ["Rejected"],
        ["Withdrawn"],
        ["Interview", "Offer"],
        ["Interview", "Rejected"],
        ["Interview", "Withdrawn"],
        ["Interview", "Offer", "Rejected"],
        ["Interview", "Offer", "Withdrawn"],
    ],
)
def test_valid_status_transitions(client, auth_headers, make_application, path):
    application = make_application()
    for status in path:
        response = patch_status(client, auth_headers, application["id"], status)
        assert response.status_code == 200, f"-> {status}: {response.text}"
    assert response.json()["status"] == path[-1]


@pytest.mark.parametrize(
    ("setup", "target"),
    [
        ([], "Offer"),
        (["Interview"], "Applied"),
        (["Interview", "Offer"], "Interview"),
        (["Interview", "Offer"], "Applied"),
        (["Rejected"], "Applied"),
        (["Rejected"], "Interview"),
        (["Withdrawn"], "Applied"),
        (["Withdrawn"], "Interview"),
    ],
)
def test_invalid_status_transitions(
    client, auth_headers, make_application, setup, target
):
    application = make_application()
    for status in setup:
        assert (
            patch_status(client, auth_headers, application["id"], status).status_code
            == 200
        )

    response = patch_status(client, auth_headers, application["id"], target)
    assert response.status_code == 409
    assert "Cannot change status" in response.json()["detail"]

    current = client.get(
        f"/applications/{application['id']}", headers=auth_headers
    ).json()
    assert current["status"] == (setup[-1] if setup else "Applied")


def test_unknown_status_value_rejected(client, auth_headers, make_application):
    application = make_application()
    assert (
        patch_status(client, auth_headers, application["id"], "Hired").status_code
        == 422
    )


# ---------- delete ----------


def test_delete_application(client, auth_headers, make_application):
    application = make_application()
    assert (
        client.delete(
            f"/applications/{application['id']}", headers=auth_headers
        ).status_code
        == 204
    )
    assert (
        client.get(
            f"/applications/{application['id']}", headers=auth_headers
        ).status_code
        == 404
    )


def test_delete_missing_application(client, auth_headers):
    assert client.delete("/applications/9999", headers=auth_headers).status_code == 404


# ---------- notes ----------


def test_set_and_clear_notes(client, auth_headers, make_application):
    application = make_application()
    url = f"/applications/{application['id']}/notes"

    response = client.put(
        url, json={"notes": "Referred by a friend"}, headers=auth_headers
    )
    assert response.status_code == 200
    assert response.json()["notes"] == "Referred by a friend"

    response = client.put(url, json={"notes": None}, headers=auth_headers)
    assert response.json()["notes"] is None


def test_notes_update_replaces_previous_value(client, auth_headers, make_application):
    application = make_application(notes="first")
    url = f"/applications/{application['id']}/notes"
    assert (
        client.put(url, json={"notes": "second"}, headers=auth_headers).json()["notes"]
        == "second"
    )


def test_notes_too_long(client, auth_headers, make_application):
    application = make_application()
    response = client.put(
        f"/applications/{application['id']}/notes",
        json={"notes": "x" * 5001},
        headers=auth_headers,
    )
    assert response.status_code == 422


def test_notes_on_missing_application(client, auth_headers):
    response = client.put(
        "/applications/9999/notes", json={"notes": "x"}, headers=auth_headers
    )
    assert response.status_code == 404


# ---------- ownership ----------


def test_other_user_cannot_access_application(
    client, auth_headers, other_headers, make_application
):
    application = make_application()
    url = f"/applications/{application['id']}"

    assert client.get(url, headers=other_headers).status_code == 404
    assert (
        client.patch(url, json={"role": "Hacked"}, headers=other_headers).status_code
        == 404
    )
    assert (
        client.put(
            f"{url}/notes", json={"notes": "x"}, headers=other_headers
        ).status_code
        == 404
    )
    assert client.delete(url, headers=other_headers).status_code == 404

    # The owner's data is untouched.
    still_there = client.get(url, headers=auth_headers)
    assert still_there.status_code == 200
    assert still_there.json()["role"] == "Backend Engineer"


def test_list_only_returns_own_applications(
    client, auth_headers, other_headers, company, make_application
):
    make_application()
    client.post(
        "/applications",
        json={"company_id": company["id"], "role": "Bob's job"},
        headers=other_headers,
    )

    alice = client.get("/applications", headers=auth_headers).json()
    bob = client.get("/applications", headers=other_headers).json()
    assert alice["total"] == 1 and alice["items"][0]["role"] == "Backend Engineer"
    assert bob["total"] == 1 and bob["items"][0]["role"] == "Bob's job"
