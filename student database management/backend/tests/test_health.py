def test_health_returns_ok_in_api_envelope(client):
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.get_json() == {"data": {"status": "ok"}}


def test_health_allows_configured_frontend_origin(client):
    response = client.get(
        "/api/v1/health",
        headers={"Origin": "http://localhost:5173"},
    )

    assert response.headers["Access-Control-Allow-Origin"] == "http://localhost:5173"
