import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from fastapi.testclient import TestClient

from app.database import Base, get_db
from app.main import app
from app.models import User, Book, Playlist, Song, PlaylistSong
from app.auth import create_access_token

@pytest.fixture
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()

    users = [
        User(
            id="user-a",
            email="user-a@test.local",
            password_hash="test-only-hash",
            role="user",
        ),
        User(
            id="user-b",
            email="user-b@test.local",
            password_hash="test-only-hash",
            role="user",
        ),
        User(
            id="admin",
            email="admin@test.local",
            password_hash="test-only-hash",
            role="admin",
        ),
    ]

    db.add_all(users)
    db.flush()

    playlist_data = [
        {
            "id": "pl_101",
            "title": "Gone Girl Nights",
            "book_title": "Gone Girl",
            "book_author": "Gillian Flynn",
            "mood": "dark",
            "intensity": 70,
            "song_title": "Song A",
            "artist": "Artist A",
            "owner_id": "user-a",
        },
        {
            "id": "pl_102",
            "title": "Dune Atmosphere",
            "book_title": "Dune",
            "book_author": "Frank Herbert",
            "mood": "mysterious",
            "intensity": 80,
            "song_title": "Song B",
            "artist": "Artist B",
            "owner_id": "user-a",
        },
        {
            "id": "pl_103",
            "title": "Ocean Eyes",
            "book_title": "The Great Gatsby",
            "book_author": "F. Scott Fitzgerald",
            "mood": "tense",
            "intensity": 60,
            "song_title": "Song C",
            "artist": "Artist C",
            "owner_id": "user-b",
        },
        {
            "id": "pl_104",
            "title": "Dreaming",
            "book_title": "The Hobbit",
            "book_author": "J.R.R. Tolkien",
            "mood": "dreamy",
            "intensity": 40,
            "song_title": "Song D",
            "artist": "Artist D",
            "owner_id": "user-b",
        },
        {
            "id": "pl_105",
            "title": "Admin Playlist",
            "book_title": "Pride and Prejudice",
            "book_author": "Jane Austen",
            "mood": "romantic",
            "intensity": 50,
            "song_title": "Song E",
            "artist": "Artist E",
            "owner_id": "admin",
        },
    ]

    for item in playlist_data:
        book = Book(
            title=item["book_title"],
            author=item["book_author"],
        )

        song = Song(
            title=item["song_title"],
            artist=item["artist"],
        )

        playlist = Playlist(
            id=item["id"],
            title=item["title"],
            book=book,
            mood=item["mood"],
            intensity=item["intensity"],
            owner_id=item["owner_id"],
        )

        playlist.playlist_songs.append(
            PlaylistSong(
                song=song,
                position=1,
            )
        )

        db.add(playlist)

    db.commit()

    yield db

    db.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()

@pytest.fixture
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()

@pytest.fixture
def user_headers(db_session):
    user = db_session.query(User).filter(User.id == "user-a").first()
    token = create_access_token(user)

    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def other_user_headers(db_session):
    user = db_session.query(User).filter(User.id == "user-b").first()
    token = create_access_token(user)

    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def admin_headers(db_session):
    user = db_session.query(User).filter(User.id == "admin").first()
    token = create_access_token(user)

    return {"Authorization": f"Bearer {token}"}