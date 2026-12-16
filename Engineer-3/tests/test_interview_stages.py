from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import InterviewStage


def stages_url(application_id: int) -> str:
    return f"/applications/{application_id}/stages"


def test_create_stage_defaults(client, auth_headers, make_application):
    application = make_application()
    response = client.post(
        stages_url(application["id"]),
        json={"stage_name": "HR Screen"},
        headers=auth_headers,
    )
    assert response.status_code == 201
    body = response.json()
    assert body["outcome"] == "Pending"
    assert body["application_id"] == application["id"]
    assert body["stage_name"] == "HR Screen"


def test_create_stage_with_details(client, auth_headers, make_application):
    application = make_application()
    response = client.post(
        stages_url(application["id"]),
        json={
            "stage_name": "Technical",
            "scheduled_at": "2026-11-01T10:00:00",
            "details": "System design",
        },
        headers=auth_headers,
    )
    assert response.status_code == 201
    assert response.json()["details"] == "System design"
    assert response.json()["scheduled_at"].startswith("2026-11-01T10:00:00")


def test_create_stage_validation(client, auth_headers, make_application):
    application = make_application()
    url = stages_url(application["id"])
    assert (
        client.post(url, json={"stage_name": ""}, headers=auth_headers).status_code
        == 422
    )
    assert client.post(url, json={}, headers=auth_headers).status_code == 422
    bad_outcome = {"stage_name": "X", "outcome": "Maybe"}
    assert client.post(url, json=bad_outcome, headers=auth_headers).status_code == 422


def test_create_stage_on_missing_application(client, auth_headers):
    response = client.post(
        stages_url(9999), json={"stage_name": "X"}, headers=auth_headers
    )
    assert response.status_code == 404


def test_list_stages_ordered_by_schedule(client, auth_headers, make_application):
    application = make_application()
    url = stages_url(application["id"])
    client.post(
        url,
        json={"stage_name": "Later", "scheduled_at": "2026-11-05T10:00:00"},
        headers=auth_headers,
    )
    client.post(
        url,
        json={"stage_name": "Earlier", "scheduled_at": "2026-11-01T10:00:00"},
        headers=auth_headers,
    )

    names = [s["stage_name"] for s in client.get(url, headers=auth_headers).json()]
    assert names == ["Earlier", "Later"]


def test_list_stages_on_missing_application(client, auth_headers):
    assert client.get(stages_url(9999), headers=auth_headers).status_code == 404


def test_update_stage(client, auth_headers, make_application):
    application = make_application()
    url = stages_url(application["id"])
    stage = client.post(
        url, json={"stage_name": "Technical", "details": "x"}, headers=auth_headers
    ).json()

    response = client.patch(
        f"{url}/{stage['id']}",
        json={"outcome": "Passed", "details": None},
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["outcome"] == "Passed"
    assert response.json()["details"] is None


def test_update_stage_rejects_invalid_outcome(client, auth_headers, make_application):
    application = make_application()
    url = stages_url(application["id"])
    stage = client.post(
        url, json={"stage_name": "Technical"}, headers=auth_headers
    ).json()
    response = client.patch(
        f"{url}/{stage['id']}", json={"outcome": "Maybe"}, headers=auth_headers
    )
    assert response.status_code == 422


def test_update_stage_ignores_null_outcome(client, auth_headers, make_application):
    application = make_application()
    url = stages_url(application["id"])
    stage = client.post(
        url, json={"stage_name": "Technical"}, headers=auth_headers
    ).json()
    response = client.patch(
        f"{url}/{stage['id']}", json={"outcome": None}, headers=auth_headers
    )
    assert response.status_code == 200
    assert response.json()["outcome"] == "Pending"


def test_update_missing_stage(client, auth_headers, make_application):
    application = make_application()
    response = client.patch(
        f"{stages_url(application['id'])}/9999",
        json={"outcome": "Passed"},
        headers=auth_headers,
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Interview stage not found"


def test_delete_stage(client, auth_headers, make_application):
    application = make_application()
    url = stages_url(application["id"])
    stage = client.post(
        url, json={"stage_name": "Technical"}, headers=auth_headers
    ).json()

    assert (
        client.delete(f"{url}/{stage['id']}", headers=auth_headers).status_code == 204
    )
    assert client.get(url, headers=auth_headers).json() == []
    assert (
        client.delete(f"{url}/{stage['id']}", headers=auth_headers).status_code == 404
    )


def test_stage_cannot_be_reached_through_another_application(
    client, auth_headers, make_application
):
    first = make_application(role="First")
    second = make_application(role="Second")
    stage = client.post(
        stages_url(first["id"]), json={"stage_name": "X"}, headers=auth_headers
    ).json()

    response = client.patch(
        f"{stages_url(second['id'])}/{stage['id']}",
        json={"outcome": "Passed"},
        headers=auth_headers,
    )
    assert response.status_code == 404


def test_other_user_cannot_touch_stages(
    client, auth_headers, other_headers, make_application
):
    application = make_application()
    url = stages_url(application["id"])
    stage = client.post(
        url, json={"stage_name": "Technical"}, headers=auth_headers
    ).json()

    assert client.get(url, headers=other_headers).status_code == 404
    assert (
        client.post(url, json={"stage_name": "Evil"}, headers=other_headers).status_code
        == 404
    )
    assert (
        client.patch(
            f"{url}/{stage['id']}", json={"outcome": "Failed"}, headers=other_headers
        ).status_code
        == 404
    )
    assert (
        client.delete(f"{url}/{stage['id']}", headers=other_headers).status_code == 404
    )

    owner_view = client.get(url, headers=auth_headers).json()
    assert len(owner_view) == 1 and owner_view[0]["outcome"] == "Pending"


def test_stages_require_auth(client):
    assert client.get(stages_url(1)).status_code == 401


def test_deleting_application_removes_its_stages(
    client, auth_headers, make_application, sync_engine
):
    application = make_application()
    client.post(
        stages_url(application["id"]), json={"stage_name": "X"}, headers=auth_headers
    )

    assert (
        client.delete(
            f"/applications/{application['id']}", headers=auth_headers
        ).status_code
        == 204
    )

    with Session(sync_engine) as session:
        assert session.scalar(select(func.count()).select_from(InterviewStage)) == 0
