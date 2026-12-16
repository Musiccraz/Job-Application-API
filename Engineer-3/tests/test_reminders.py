def run_reminders(client, headers):
    response = client.post("/reminders/run", headers=headers)
    assert response.status_code == 202
    return client.get("/reminders", headers=headers).json()


def test_no_reminders_when_nothing_is_eligible(client, auth_headers, make_application):
    make_application()
    assert run_reminders(client, auth_headers) == []


def test_reminder_created_after_eight_days(
    client, auth_headers, make_application, backdate
):
    application = make_application(role="Platform Engineer")
    backdate(application["id"], 8)

    reminders = run_reminders(client, auth_headers)
    assert len(reminders) == 1
    reminder = reminders[0]
    assert reminder["application_id"] == application["id"]
    assert reminder["company_name"] == "Acme Corp"
    assert reminder["role"] == "Platform Engineer"
    assert reminder["status"] == "Applied"
    assert reminder["reminder_period"] == 1
    assert reminder["reminded_at"]


def test_reminder_created_at_exactly_seven_days(
    client, auth_headers, make_application, backdate
):
    application = make_application()
    backdate(application["id"], 7)
    assert len(run_reminders(client, auth_headers)) == 1


def test_no_reminder_before_seven_days(
    client, auth_headers, make_application, backdate
):
    application = make_application()
    backdate(application["id"], 6)
    assert run_reminders(client, auth_headers) == []


def test_only_applied_status_gets_reminders(
    client, auth_headers, make_application, backdate
):
    application = make_application()
    client.patch(
        f"/applications/{application['id']}",
        json={"status": "Interview"},
        headers=auth_headers,
    )
    backdate(application["id"], 20)  # old, but no longer Applied
    assert run_reminders(client, auth_headers) == []


def test_running_twice_does_not_duplicate(
    client, auth_headers, make_application, backdate
):
    application = make_application()
    backdate(application["id"], 8)

    assert len(run_reminders(client, auth_headers)) == 1
    assert len(run_reminders(client, auth_headers)) == 1
    assert len(run_reminders(client, auth_headers)) == 1


def test_next_period_creates_one_new_reminder(
    client, auth_headers, make_application, backdate
):
    application = make_application()
    backdate(application["id"], 8)
    run_reminders(client, auth_headers)

    backdate(application["id"], 15)
    reminders = run_reminders(client, auth_headers)
    assert sorted(r["reminder_period"] for r in reminders) == [1, 2]

    assert len(run_reminders(client, auth_headers)) == 2


def test_each_eligible_application_gets_its_own_reminder(
    client, auth_headers, make_application, backdate
):
    first = make_application(role="One")
    second = make_application(role="Two")
    make_application(role="Fresh")
    backdate(first["id"], 9)
    backdate(second["id"], 30)

    reminders = run_reminders(client, auth_headers)
    assert {r["application_id"] for r in reminders} == {first["id"], second["id"]}


def test_reminders_are_scoped_to_the_current_user(
    client, auth_headers, other_headers, company, make_application, backdate
):
    bobs = client.post(
        "/applications",
        json={"company_id": company["id"], "role": "Bob's job"},
        headers=other_headers,
    ).json()
    backdate(bobs["id"], 10)

    assert run_reminders(client, auth_headers) == []  # Alice's run ignores Bob's data
    assert client.get("/reminders", headers=other_headers).json() == []

    bob_reminders = run_reminders(client, other_headers)
    assert len(bob_reminders) == 1
    assert bob_reminders[0]["role"] == "Bob's job"
    assert client.get("/reminders", headers=auth_headers).json() == []


def test_reminder_generation_is_logged(
    client, auth_headers, make_application, backdate, json_logs
):
    application = make_application(role="Platform Engineer")
    backdate(application["id"], 8)
    run_reminders(client, auth_headers)

    events = [line for line in json_logs() if line.get("event") == "reminder_generated"]
    assert len(events) == 1
    event = events[0]
    assert event["application_id"] == application["id"]
    assert event["company"] == "Acme Corp"
    assert event["role"] == "Platform Engineer"
    assert event["status"] == "Applied"
    assert event["reminder_period"] == 1


def test_reminders_list_pagination_bounds(client, auth_headers):
    assert client.get("/reminders?limit=0", headers=auth_headers).status_code == 422
    assert client.get("/reminders?skip=-1", headers=auth_headers).status_code == 422


def test_reminders_require_auth(client):
    assert client.post("/reminders/run").status_code == 401
    assert client.get("/reminders").status_code == 401
