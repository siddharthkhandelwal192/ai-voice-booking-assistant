def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "mode": "synthetic-demo"}


def test_chat_returns_structured_diagnostics(client):
    response = client.post(
        "/chat",
        json={"session_id": "DEMO-API-1", "message": "What is an escape room?"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["intent"] == "faq"
    assert body["route"] == "information"
    assert "state" in body


def test_voice_transport_returns_slim_contract(client):
    response = client.post(
        "/vapi/chat",
        json={"session_id": "DEMO-API-2", "message": "Hello"},
    )
    assert response.status_code == 200
    assert list(response.json()) == ["response"]


def test_invalid_empty_session_is_rejected(client):
    response = client.post("/chat", json={"session_id": "", "message": "Hello"})
    assert response.status_code == 422


def test_invalid_empty_message_is_rejected(client):
    response = client.post("/chat", json={"session_id": "DEMO-API-3", "message": ""})
    assert response.status_code == 422


def test_demo_reset_endpoint(client):
    client.post("/chat", json={"session_id": "DEMO-RESET", "message": "Five people"})
    response = client.post("/demo/reset/DEMO-RESET")
    assert response.status_code == 200
    state = client.post(
        "/chat",
        json={"session_id": "DEMO-RESET", "message": "Hello"},
    ).json()["state"]
    assert state["participants"] is None


def test_unknown_payment_booking_returns_404(client):
    response = client.post("/demo/payment/DEMO-BOOKING-999", json={"paid": True})
    assert response.status_code == 404


def test_openapi_contains_all_public_routes(client):
    schema = client.get("/openapi.json").json()
    required = {
        "/health",
        "/chat",
        "/vapi/chat",
        "/demo/reset/{session_id}",
        "/demo/bookings",
        "/demo/crm",
        "/demo/payment/{booking_id}",
    }
    assert required <= set(schema["paths"])
