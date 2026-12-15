import pytest

VALID = {
    "title": "Dune Focus",
    "bookTitle": "Dune",
    "bookAuthor": "Frank Herbert",
    "mood": "mysterious",
    "intensity": 55,
    "songs": [
        {"title": "Time", "artist": "Hans Zimmer"}
    ],
}

def err(r, status, code):
    assert r.status_code == status, r.text
    body = r.json()
    assert body["success"] is False
    assert body["error"]["code"] == code
    return body["error"]

def test_list_only_own(client, user_headers):
    response = client.get(
        "/api/v1/playlists",
        headers=user_headers,
    )

    assert response.status_code == 200

    body = response.json()

    assert {p["ownerId"] for p in body["data"]} == {"user-a"}
    assert body["meta"]["total"] == 2

def test_admin_sees_all(client, admin_headers):
    response = client.get(
        "/api/v1/playlists",
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["meta"]["total"] == 5

def test_get_own_ok_and_admin_ok(client, user_headers, admin_headers):
    own = client.get(
        "/api/v1/playlists/pl_101",
        headers=user_headers,
    )

    admin = client.get(
        "/api/v1/playlists/pl_101",
        headers=admin_headers,
    )

    assert own.status_code == 200
    assert admin.status_code == 200

@pytest.mark.parametrize("method", ["get", "put", "delete"])
def test_cross_user_access_is_404(
    client,
    user_headers,
    other_user_headers,
    method,
):
    kwargs = {"json": VALID} if method == "put" else {}

    response_a = getattr(client, method)(
        "/api/v1/playlists/pl_103",
        headers=user_headers,
        **kwargs,
    )

    response_b = getattr(client, method)(
        "/api/v1/playlists/pl_101",
        headers=other_user_headers,
        **kwargs,
    )

    err(response_a, 404, "NOT_FOUND")
    err(response_b, 404, "NOT_FOUND")

def test_admin_can_update_and_delete_any_playlist(client, admin_headers):
    update = client.put(
        "/api/v1/playlists/pl_103",
        headers=admin_headers,
        json=VALID,
    )

    assert update.status_code == 200

    delete = client.delete(
        "/api/v1/playlists/pl_104",
        headers=admin_headers,
    )

    assert delete.status_code == 200

def test_nonexistent_id_404(client, user_headers):
    response = client.get(
        "/api/v1/playlists/pl_999",
        headers=user_headers,
    )

    err(response, 404, "NOT_FOUND")

def test_owner_filter_forbidden_for_user_but_ok_for_admin(
    client,
    user_headers,
    admin_headers,
):
    forbidden = client.get(
        "/api/v1/playlists?ownerId=user-b",
        headers=user_headers,
    )

    err(forbidden, 403, "FORBIDDEN")

    admin_response = client.get(
        "/api/v1/playlists?ownerId=user-b",
        headers=admin_headers,
    )

    assert admin_response.status_code == 200
    assert admin_response.json()["meta"]["total"] == 2