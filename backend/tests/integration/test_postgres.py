import pytest
from sqlalchemy import text
from app.models import Playlist, PlaylistSong

def playlist_payload(title="PostgreSQL Integration Test"):
    return {
        "title": title,
        "bookTitle": "The Midnight Library",
        "bookAuthor": "Matt Haig",
        "mood": "dreamy",
        "intensity": 70,
        "songs": [
            {
                "title": "Test Song",
                "artist": "Test Artist",
            }
        ],
    }

def create_test_playlist(client, user_headers, title="PostgreSQL Integration Test"):
    response = client.post(
        "/api/v1/playlists",
        json=playlist_payload(title),
        headers=user_headers,
    )

    assert response.status_code == 201, response.text
    return response

def test_postgres_connection_and_migrations(pg_session):
    result = pg_session.execute(
        text("SELECT version_num FROM alembic_version")
    ).scalar_one()

    assert result == "ed5d6f1b3785"

def test_playlist_is_saved_with_related_records(
    client,
    pg_session,
    user_headers,
):
    create_test_playlist(client, user_headers)

    playlist = (
        pg_session.query(Playlist)
        .filter_by(
            title="PostgreSQL Integration Test",
            owner_id="user-a",
        )
        .one()
    )

    assert playlist.book.title == "The Midnight Library"
    assert playlist.book.author == "Matt Haig"

    assert len(playlist.playlist_songs) == 1
    assert playlist.playlist_songs[0].song.title == "Test Song"
    assert playlist.playlist_songs[0].song.artist == "Test Artist"

def test_playlist_can_be_retrieved(
    client,
    pg_session,
    user_headers,
):
    create_test_playlist(client, user_headers)

    playlist = (
        pg_session.query(Playlist)
        .filter_by(title="PostgreSQL Integration Test")
        .one()
    )

    response = client.get(
        f"/api/v1/playlists/{playlist.id}",
        headers=user_headers,
    )

    assert response.status_code == 200, response.text

def test_playlist_update_replaces_related_records(
    client,
    pg_session,
    user_headers,
):
    create_test_playlist(client, user_headers)

    playlist = (
        pg_session.query(Playlist)
        .filter_by(title="PostgreSQL Integration Test")
        .one()
    )

    updated_payload = {
        "title": "Updated PostgreSQL Playlist",
        "bookTitle": "Dune",
        "bookAuthor": "Frank Herbert",
        "mood": "mysterious",
        "intensity": 90,
        "songs": [
            {
                "title": "Updated Song",
                "artist": "Updated Artist",
            }
        ],
    }

    response = client.put(
        f"/api/v1/playlists/{playlist.id}",
        json=updated_payload,
        headers=user_headers,
    )

    assert response.status_code == 200, response.text

    pg_session.expire_all()

    updated = (
        pg_session.query(Playlist)
        .filter_by(id=playlist.id)
        .one()
    )

    assert updated.title == "Updated PostgreSQL Playlist"
    assert updated.book.title == "Dune"
    assert updated.book.author == "Frank Herbert"
    assert updated.mood == "mysterious"
    assert updated.intensity == 90

    assert len(updated.playlist_songs) == 1
    assert updated.playlist_songs[0].song.title == "Updated Song"
    assert updated.playlist_songs[0].song.artist == "Updated Artist"

def test_playlist_delete_removes_playlist_and_join_records(
    client,
    pg_session,
    user_headers,
):
    create_test_playlist(client, user_headers)

    playlist = (
        pg_session.query(Playlist)
        .filter_by(title="PostgreSQL Integration Test")
        .one()
    )

    playlist_id = playlist.id

    response = client.delete(
        f"/api/v1/playlists/{playlist_id}",
        headers=user_headers,
    )

    assert response.status_code == 200, response.text

    pg_session.expire_all()

    assert (
        pg_session.query(Playlist)
        .filter_by(id=playlist_id)
        .first()
        is None
    )

    assert (
        pg_session.query(PlaylistSong)
        .filter_by(playlist_id=playlist_id)
        .count()
        == 0
    )

def test_duplicate_playlist_title_returns_conflict(
    client,
    user_headers,
):
    first = create_test_playlist(client, user_headers)

    assert first.status_code == 201

    second = client.post(
        "/api/v1/playlists",
        json=playlist_payload(),
        headers=user_headers,
    )

    assert second.status_code == 409
    assert second.json()["success"] is False
    assert second.json()["error"]["code"] == "CONFLICT"

def test_user_cannot_access_another_users_playlist(
    client,
    pg_session,
    user_headers,
    other_user_headers,
):
    create_test_playlist(client, user_headers)

    playlist = (
        pg_session.query(Playlist)
        .filter_by(
            title="PostgreSQL Integration Test",
            owner_id="user-a",
        )
        .one()
    )

    response = client.get(
        f"/api/v1/playlists/{playlist.id}",
        headers=other_user_headers,
    )

    assert response.status_code == 404
    assert response.json()["success"] is False
    assert response.json()["error"]["code"] == "NOT_FOUND"