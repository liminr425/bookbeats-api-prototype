def err(r, status, code):
    assert r.status_code == status, r.text
    body = r.json()
    assert body["success"] is False
    assert body["error"]["code"] == code
    return body["error"]

def test_missing_token_401(client):
    err(client.get("/api/v1/playlists"), 401, "UNAUTHORIZED")

def test_invalid_token_401(client):
    err(
        client.get(
            "/api/v1/playlists",
            headers={"Authorization": "Bearer nope"},
        ),
        401,
        "UNAUTHORIZED",
    )

def test_wrong_scheme_401(client):
    err(
        client.get(
            "/api/v1/playlists",
            headers={"Authorization": "Basic user-a-token"},
        ),
        401,
        "UNAUTHORIZED",
    )

def test_auth_is_checked_before_validation(client):
    err(
        client.post("/api/v1/playlists", json={}),
        401,
        "UNAUTHORIZED",
    )

def test_list_meta(client, user_headers):
    response = client.get(
        "/api/v1/playlists",
        headers=user_headers,
    )

    assert response.json()["meta"] == {
        "total": 2,
        "page": 1,
        "perPage": 10,
    }

def test_pagination(client, admin_headers):
    response = client.get(
        "/api/v1/playlists?page=2&perPage=2",
        headers=admin_headers,
    ).json()

    assert len(response["data"]) == 2
    assert response["meta"] == {
        "total": 5,
        "page": 2,
        "perPage": 2,
    }

def test_filter_by_mood_and_search(client, admin_headers):
    mood_response = client.get(
        "/api/v1/playlists?mood=tense",
        headers=admin_headers,
    ).json()

    search_response = client.get(
        "/api/v1/playlists?q=dune",
        headers=admin_headers,
    ).json()

    assert mood_response["meta"]["total"] == 1
    assert search_response["meta"]["total"] == 1

def test_405_keeps_allow_header(client, user_headers):
    response = client.patch(
        "/api/v1/playlists/pl_101",
        headers=user_headers,
        json={},
    )

    err(response, 405, "METHOD_NOT_ALLOWED")
    assert "allow" in response.headers

def test_unknown_route_404(client):
    err(
        client.get("/api/v1/nothing"),
        404,
        "NOT_FOUND",
    )

def test_greeting_is_html_with_project_info(client):
    response = client.get("/api/v1/greeting")

    assert response.status_code == 200
    assert response.headers["content-type"] == "text/html; charset=utf-8"
    assert "Welcome to BookBeats" in response.text
    assert "/api/v1/playlists/{id}" in response.text
    assert "viewport" in response.text
