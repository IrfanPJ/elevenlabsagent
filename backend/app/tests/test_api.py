from __future__ import annotations


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_login_success(client):
    response = client.post("/api/v1/auth/login", json={"username": "admin", "password": "changeme"})
    assert response.status_code == 200
    assert "access_token" in response.json()


def test_login_failure(client):
    response = client.post("/api/v1/auth/login", json={"username": "admin", "password": "wrong"})
    assert response.status_code == 401


def test_protected_endpoint_requires_auth(client):
    response = client.get("/api/v1/calls")
    assert response.status_code == 401


def test_list_calls_authenticated(client, auth_headers):
    response = client.get("/api/v1/calls", headers=auth_headers)
    assert response.status_code == 200
    body = response.json()
    assert "items" in body
    assert "total" in body


def test_create_and_list_leads(client, auth_headers):
    create_response = client.post(
        "/api/v1/leads",
        json={"full_name": "API Test Lead", "phone": "+15550009999"},
        headers=auth_headers,
    )
    assert create_response.status_code == 201
    lead = create_response.json()
    assert lead["status"] == "new"

    list_response = client.get("/api/v1/leads", headers=auth_headers)
    assert list_response.status_code == 200
    assert list_response.json()["total"] >= 1


def test_faq_list_seeded(client, auth_headers):
    response = client.get("/api/v1/faq", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["total"] >= 1


def test_analytics_overview(client, auth_headers):
    response = client.get("/api/v1/analytics/overview", headers=auth_headers)
    assert response.status_code == 200
    body = response.json()
    assert "total_calls" in body


def test_elevenlabs_tool_webhook_search_faq(client):
    response = client.post("/api/v1/webhooks/elevenlabs/tools/search_faq", json={"query": "refund"})
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["result"]["found"] is True


def test_elevenlabs_tool_webhook_unknown_tool(client):
    response = client.post("/api/v1/webhooks/elevenlabs/tools/does_not_exist", json={})
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is False
