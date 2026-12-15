def err(r, status, code):
    assert r.status_code == status, r.text
    body = r.json()
    assert body["success"] is False
    assert body["error"]["code"] == code
    return body["error"]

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

def test_create_201_and_owner_is_caller(client, user_headers):
    response = client.post(
        "/api/v1/playlists",
        headers=user_headers,
        json=VALID,
    )

    assert response.status_code == 201

    created = response.json()["data"]

    assert created["ownerId"] == "user-a"
    assert created["id"]
    assert created["title"] == "Dune Focus"

    detail = client.get(
        f"/api/v1/playlists/{created['id']}",
        headers=user_headers,
    )

    assert detail.status_code == 200


def test_create_defaults_intensity_to_50(client, user_headers):
    body = {k: v for k, v in VALID.items() if k != "intensity"}

    response = client.post(
        "/api/v1/playlists",
        headers=user_headers,
        json=body,
    )

    assert response.status_code == 201
    assert response.json()["data"]["intensity"] == 50


def test_duplicate_title_409_but_other_user_ok(
    client,
    user_headers,
    other_user_headers,
):
    first = client.post(
        "/api/v1/playlists",
        headers=user_headers,
        json=VALID,
    )

    assert first.status_code == 201

    duplicate = client.post(
        "/api/v1/playlists",
        headers=user_headers,
        json=VALID,
    )

    err(duplicate, 409, "CONFLICT")

    other_user = client.post(
        "/api/v1/playlists",
        headers=other_user_headers,
        json=VALID,
    )

    assert other_user.status_code == 201


def test_put_replaces_and_keeps_owner(client, admin_headers):
    response = client.put(
        "/api/v1/playlists/pl_101",
        headers=admin_headers,
        json=VALID,
    )

    assert response.status_code == 200

    playlist = response.json()["data"]

    assert playlist["title"] == "Dune Focus"
    assert playlist["ownerId"] == "user-a"
    assert playlist["createdAt"]


def test_put_own_title_ok_but_other_playlists_title_conflicts(
    client,
    user_headers,
):
    same = {
        **VALID,
        "title": "Gone Girl Nights",
    }

    response = client.put(
        "/api/v1/playlists/pl_101",
        headers=user_headers,
        json=same,
    )

    assert response.status_code == 200

    conflict = client.put(
        "/api/v1/playlists/pl_102",
        headers=user_headers,
        json=same,
    )

    err(conflict, 409, "CONFLICT")


def test_put_nonexistent_404(client, user_headers):
    response = client.put(
        "/api/v1/playlists/pl_999",
        headers=user_headers,
        json=VALID,
    )

    err(response, 404, "NOT_FOUND")


def test_delete_then_gone(client, user_headers):
    response = client.delete(
        "/api/v1/playlists/pl_101",
        headers=user_headers,
    )

    assert response.status_code == 200
    assert response.json()["data"] is None

    missing = client.get(
        "/api/v1/playlists/pl_101",
        headers=user_headers,
    )

    err(missing, 404, "NOT_FOUND")


def test_delete_nonexistent_404(client, user_headers):
    response = client.delete(
        "/api/v1/playlists/pl_999",
        headers=user_headers,
    )

    err(response, 404, "NOT_FOUND")