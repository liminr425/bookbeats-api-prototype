from types import SimpleNamespace

import pytest

from app.models import Playlist, PlaylistSong
from app.routes import playlists

def fake_soundtrack():
    songs = [
        SimpleNamespace(
            title=f"Song {i}",
            artist=f"Artist {i}",
            reason="This song reflects the book's emotional atmosphere.",
        )
        for i in range(10)
    ]

    return SimpleNamespace(
        songs=songs,
        overall_explanation=(
            "This soundtrack follows the emotional journey of the book."
        ),
    )

def generation_payload(title="AI Test Playlist"):
    return {
        "title": title,
        "bookTitle": "The Midnight Library",
        "bookAuthor": "Matt Haig",
        "mood": "dreamy",
        "intensity": 70,
    }

def test_generate_playlist_success(
    client, user_headers, db_session, monkeypatch
):
    monkeypatch.setattr(
        playlists,
        "generate_soundtrack",
        lambda **kwargs: fake_soundtrack(),
    )

    response = client.post(
        "/api/v1/playlists/generate",
        json=generation_payload(),
        headers=user_headers,
    )

    assert response.status_code == 201, response.text

    body = response.json()
    assert body["success"] is True

    data = body["data"]
    assert data["title"] == "AI Test Playlist"
    assert data["bookTitle"] == "The Midnight Library"
    assert data["aiExplanation"]
    assert len(data["songs"]) == 10
    assert len(data["songReasons"]) == 10

    playlist = (
        db_session.query(Playlist)
        .filter_by(title="AI Test Playlist", owner_id="user-a")
        .one()
    )

    assert playlist.book.title == "The Midnight Library"
    assert len(playlist.playlist_songs) == 10

def test_generate_playlist_invalid_ai_response_returns_502(
    client, user_headers, monkeypatch
):
    def invalid_generation(**kwargs):
        raise ValueError("Invalid AI response")

    monkeypatch.setattr(
        playlists,
        "generate_soundtrack",
        invalid_generation,
    )

    response = client.post(
        "/api/v1/playlists/generate",
        json=generation_payload(),
        headers=user_headers,
    )

    assert response.status_code == 502
    body = response.json()
    assert body["success"] is False
    assert body["error"]["code"] == "AI_INVALID_RESPONSE"

def test_generate_playlist_ai_service_failure_returns_503(
    client, user_headers, monkeypatch
):
    def failed_generation(**kwargs):
        raise RuntimeError("Gemini unavailable")

    monkeypatch.setattr(
        playlists,
        "generate_soundtrack",
        failed_generation,
    )

    response = client.post(
        "/api/v1/playlists/generate",
        json=generation_payload(),
        headers=user_headers,
    )

    assert response.status_code == 503
    body = response.json()
    assert body["success"] is False
    assert body["error"]["code"] == "AI_SERVICE_UNAVAILABLE"

def test_generate_playlist_unexpected_ai_error_returns_503(
    client, user_headers, monkeypatch
):
    def unexpected_generation(**kwargs):
        raise Exception("Unexpected failure")

    monkeypatch.setattr(
        playlists,
        "generate_soundtrack",
        unexpected_generation,
    )

    response = client.post(
        "/api/v1/playlists/generate",
        json=generation_payload(),
        headers=user_headers,
    )

    assert response.status_code == 503
    body = response.json()
    assert body["success"] is False
    assert body["error"]["code"] == "AI_SERVICE_UNAVAILABLE"

def test_generate_playlist_duplicate_title_returns_409(
    client, user_headers, monkeypatch
):
    monkeypatch.setattr(
        playlists,
        "generate_soundtrack",
        lambda **kwargs: fake_soundtrack(),
    )

    first = client.post(
        "/api/v1/playlists/generate",
        json=generation_payload(),
        headers=user_headers,
    )
    assert first.status_code == 201, first.text

    second = client.post(
        "/api/v1/playlists/generate",
        json=generation_payload(),
        headers=user_headers,
    )

    assert second.status_code == 409
    body = second.json()
    assert body["success"] is False
    assert body["error"]["code"] == "CONFLICT"