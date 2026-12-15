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

def fields(r):
    return {
        item["field"]: item["message"]
        for item in err(r, 400, "VALIDATION_ERROR")["details"]
    }

def post(client, user_headers, body):
    return client.post(
        "/api/v1/playlists",
        headers=user_headers,
        json=body,
    )

def test_missing_required_fields(client, user_headers):
    assert {"title", "bookTitle", "mood", "songs"} <= set(
        fields(post(client, user_headers, {}))
    )

def test_short_title(client, user_headers):
    assert "title" in fields(
        post(client, user_headers, {**VALID, "title": "ab"})
    )

def test_whitespace_only_title_rejected(client, user_headers):
    assert "title" in fields(
        post(client, user_headers, {**VALID, "title": "     "})
    )

def test_wrong_types_and_ranges(client, user_headers):
    assert "intensity" in fields(
        post(client, user_headers, {**VALID, "intensity": "50"})
    )

    assert "intensity" in fields(
        post(client, user_headers, {**VALID, "intensity": 101})
    )

def test_bad_mood_and_empty_songs(client, user_headers):
    assert "mood" in fields(
        post(client, user_headers, {**VALID, "mood": "angry"})
    )

    assert "songs" in fields(
        post(client, user_headers, {**VALID, "songs": []})
    )

def test_nested_song_error_path(client, user_headers):
    assert "songs[0].artist" in fields(
        post(
            client,
            user_headers,
            {**VALID, "songs": [{"title": "x"}]},
        )
    )

def test_unknown_and_ownerId_fields_rejected(client, user_headers):
    errors = fields(
        post(
            client,
            user_headers,
            {**VALID, "ownerId": "admin", "foo": 1},
        )
    )

    assert errors["ownerId"] == "Unknown field."
    assert errors["foo"] == "Unknown field."

def test_invalid_json_body(client, user_headers):
    response = client.post(
        "/api/v1/playlists",
        headers={
            **user_headers,
            "Content-Type": "application/json",
        },
        content="{bad",
    )

    assert fields(response) == {
        "body": "Request body must be valid JSON."
    }

def test_bad_query_params(client, user_headers):
    assert "page" in fields(
        client.get(
            "/api/v1/playlists?page=0",
            headers=user_headers,
        )
    )
    assert "perPage" in fields(
        client.get(
            "/api/v1/playlists?perPage=500",
            headers=user_headers,
        )
    )
    assert "mood" in fields(
        client.get(
            "/api/v1/playlists?mood=angry",
            headers=user_headers,
        )
    )

def test_put_validates_body_too(client, user_headers):
    response = client.put(
        "/api/v1/playlists/pl_101",
        headers=user_headers,
        json={**VALID, "title": "ab"},
    )

    assert "title" in fields(response)