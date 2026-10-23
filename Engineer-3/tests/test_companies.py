def test_create_company(client, auth_headers):
    response = client.post(
        "/companies",
        json={"name": "  Globex  ", "website": "https://globex.example"},
        headers=auth_headers,
    )
    assert response.status_code == 201
    assert response.json()["name"] == "Globex"


def test_duplicate_company(client, auth_headers):
    client.post("/companies", json={"name": "Globex"}, headers=auth_headers)
    response = client.post("/companies", json={"name": "Globex"}, headers=auth_headers)
    assert response.status_code == 409


def test_company_name_required(client, auth_headers):
    response = client.post("/companies", json={"name": "   "}, headers=auth_headers)
    assert response.status_code == 422


def test_list_companies_sorted_by_name(client, auth_headers):
    for name in ("Zeta", "Alpha", "Mid"):
        client.post("/companies", json={"name": name}, headers=auth_headers)
    names = [c["name"] for c in client.get("/companies", headers=auth_headers).json()]
    assert names == ["Alpha", "Mid", "Zeta"]


def test_companies_require_auth(client):
    assert client.get("/companies").status_code == 401
    assert client.post("/companies", json={"name": "X"}).status_code == 401
