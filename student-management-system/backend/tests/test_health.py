def test_health_returns_api_status(client):
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json == {"data": {"status": "ok"}}


def test_unknown_route_returns_json_404(client):
    response = client.get("/api/v1/missing")

    assert response.status_code == 404
    assert response.json["error"]["code"] == "NOT_FOUND"


def test_cors_is_limited_to_configured_frontend_origin(client):
    response = client.get(
        "/api/v1/health",
        headers={"Origin": "http://localhost:5173"},
    )

    assert response.headers["Access-Control-Allow-Origin"] == "http://localhost:5173"
