from typing import Optional
from uuid import uuid4
import logging

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from ..auth import current_user
from ..database import get_db
from ..errors import ApiError, ok
from ..models import Book, Playlist, PlaylistSong, Song
from ..schemas import Mood, PlaylistInput, GeneratePlaylistInput
from ..services.gemini import generate_soundtrack

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/playlists", tags=["playlists"])

def _format_date(value):
    return value.isoformat().replace("+00:00", "Z")

def _serialize(playlist: Playlist) -> dict:
    return {
        "id": playlist.id,
        "title": playlist.title,
        "bookTitle": playlist.book.title,
        "bookAuthor": playlist.book.author,
        "mood": playlist.mood,
        "intensity": playlist.intensity,
        "songs": [
            {
                "title": item.song.title,
                "artist": item.song.artist,
            }
            for item in playlist.playlist_songs
        ],
        "ownerId": playlist.owner_id,
        "createdAt": _format_date(playlist.created_at),
        "updatedAt": _format_date(playlist.updated_at),
    }

def _find_accessible(
    db: Session,
    playlist_id: str,
    user: dict,
) -> Playlist:
    playlist = (
        db.query(Playlist)
        .options(
            joinedload(Playlist.book),
            joinedload(Playlist.playlist_songs).joinedload(
                PlaylistSong.song
            ),
        )
        .filter(Playlist.id == playlist_id)
        .first()
    )

    if (
        playlist is None
        or (
            user["role"] != "admin"
            and playlist.owner_id != user["id"]
        )
    ):
        raise ApiError(404, "NOT_FOUND", "Playlist not found.")

    return playlist

def _check_title_free(
    db: Session,
    owner_id: str,
    title: str,
    exclude_id: Optional[str] = None,
) -> None:
    query = db.query(Playlist).filter(
        Playlist.owner_id == owner_id,
        func.lower(Playlist.title) == title.lower(),
    )

    if exclude_id is not None:
        query = query.filter(Playlist.id != exclude_id)

    if query.first() is not None:
        raise ApiError(
            409,
            "CONFLICT",
            f"A playlist titled '{title}' already exists for this user.",
        )

def _get_or_create_book(
    db: Session,
    title: str,
    author: Optional[str],
) -> Book:
    book_query = db.query(Book).filter(
        func.lower(Book.title) == title.lower(),
    )

    if author is None:
        book_query = book_query.filter(Book.author.is_(None))
    else:
        book_query = book_query.filter(
            func.lower(Book.author) == author.lower()
        )

    book = book_query.first()

    if book is None:
        book = Book(title=title, author=author)
        db.add(book)
        db.flush()

    return book

def _replace_playlist_songs(
    db: Session,
    playlist: Playlist,
    songs: list,
) -> None:
    playlist.playlist_songs.clear()
    db.flush()

    for position, song_data in enumerate(songs, start=1):
        title = song_data["title"].strip()
        artist = song_data["artist"].strip()

        song = (
            db.query(Song)
            .filter(
                func.lower(Song.title) == title.lower(),
                func.lower(Song.artist) == artist.lower(),
            )
            .first()
        )

        if song is None:
            song = Song(title=title, artist=artist)
            db.add(song)
            db.flush()

        playlist_song = PlaylistSong(
            song=song,
            position=position,
            reason=song_data.get("reason"),
        )
        playlist.playlist_songs.append(playlist_song)

@router.get("")
def list_playlists(
    db: Session = Depends(get_db),
    user: dict = Depends(current_user),
    page: int = Query(1, ge=1),
    perPage: int = Query(10, ge=1, le=50),
    mood: Optional[Mood] = Query(None),
    q: Optional[str] = Query(None, min_length=1, max_length=100),
    ownerId: Optional[str] = Query(None, min_length=1, max_length=50),
):
    if ownerId is not None and user["role"] != "admin":
        raise ApiError(
            403,
            "FORBIDDEN",
            "Only administrators can filter playlists by owner.",
        )

    query = db.query(Playlist)

    if user["role"] != "admin":
        query = query.filter(Playlist.owner_id == user["id"])
    elif ownerId is not None:
        query = query.filter(Playlist.owner_id == ownerId)

    if mood is not None:
        query = query.filter(Playlist.mood == mood)

    if q is not None:
        search = f"%{q}%"
        query = (
            query.join(Playlist.book)
            .filter(
                or_(
                    Playlist.title.ilike(search),
                    Book.title.ilike(search),
                )
            )
        )

    total = query.count()
    start = (page - 1) * perPage

    items = (
        query.options(
            joinedload(Playlist.book),
            joinedload(Playlist.playlist_songs).joinedload(
                PlaylistSong.song
            ),
        )
        .order_by(
            Playlist.created_at.desc(),
            Playlist.id.desc(),
        )
        .offset(start)
        .limit(perPage)
        .all()
    )

    return ok(
        "Playlists retrieved successfully.",
        [_serialize(item) for item in items],
        {"total": total, "page": page, "perPage": perPage},
    )

@router.post("/generate", status_code=201)
def generate_playlist(
    payload: GeneratePlaylistInput,
    db: Session = Depends(get_db),
    user: dict = Depends(current_user),
):
    _check_title_free(db, user["id"], payload.title)

    try:
        generated = generate_soundtrack(
            book_title=payload.bookTitle,
            book_author=payload.bookAuthor or "Unknown",
            mood=payload.mood,
            intensity=payload.intensity,
            book_description=payload.bookDescription,
        )
    except ValueError:
        logger.exception("Gemini returned an invalid soundtrack response.")
        raise ApiError(
            502,
            "AI_INVALID_RESPONSE",
            "The AI service returned an invalid response.",
        )
    except RuntimeError:
        logger.exception("Gemini configuration or runtime error.")
        raise ApiError(
            503,
            "AI_SERVICE_UNAVAILABLE",
            "The AI service is currently unavailable.",
        )
    except Exception:
        logger.exception("Unexpected error during soundtrack generation.")
        raise ApiError(
            503,
            "AI_SERVICE_UNAVAILABLE",
            "The AI service is currently unavailable.",
        )

    try:
        book = _get_or_create_book(
            db,
            payload.bookTitle,
            payload.bookAuthor,
        )

        playlist = Playlist(
            id=f"pl_{uuid4().hex[:16]}",
            title=payload.title,
            book=book,
            mood=payload.mood,
            intensity=payload.intensity,
            owner_id=user["id"],
        )

        db.add(playlist)
        db.flush()

        generated_songs = [
            {
                "title": song.title,
                "artist": song.artist,
                "reason": song.reason,
            }
            for song in generated.songs
        ]

        _replace_playlist_songs(db, playlist, generated_songs)

        db.commit()

        playlist = _find_accessible(db, playlist.id, user)

    except IntegrityError:
        db.rollback()
        raise ApiError(
            409,
            "CONFLICT",
            "A playlist with this title already exists for this user.",
        )

    except Exception:
        db.rollback()
        logger.exception("Failed to save generated playlist.")
        raise

    return ok(
        "AI-generated playlist created successfully.",
        {
            **_serialize(playlist),
            "aiExplanation": generated.overall_explanation,
            "songReasons": [
                {
                    "title": song.title,
                    "artist": song.artist,
                    "reason": song.reason,
                }
                for song in generated.songs
            ],
        },
    )

@router.get("/{playlist_id}")
def get_playlist(
    playlist_id: str,
    db: Session = Depends(get_db),
    user: dict = Depends(current_user),
):
    playlist = _find_accessible(db, playlist_id, user)

    return ok(
        "Playlist retrieved successfully.",
        _serialize(playlist),
    )

@router.post("", status_code=201)
def create_playlist(
    payload: PlaylistInput,
    db: Session = Depends(get_db),
    user: dict = Depends(current_user),
):
    _check_title_free(db, user["id"], payload.title)

    try:
        book = _get_or_create_book(
            db,
            payload.bookTitle,
            payload.bookAuthor,
        )

        playlist = Playlist(
            id=f"pl_{uuid4().hex[:16]}",
            title=payload.title,
            book=book,
            mood=payload.mood,
            intensity=payload.intensity,
            owner_id=user["id"],
        )

        db.add(playlist)
        db.flush()

        songs = [
            song.model_dump()
            for song in payload.songs
        ]

        _replace_playlist_songs(db, playlist, songs)

        db.commit()

        playlist = _find_accessible(db, playlist.id, user)

    except IntegrityError:
        db.rollback()
        raise ApiError(
            409,
            "CONFLICT",
            "A playlist with this title already exists for this user.",
        )

    return ok(
        "Playlist created successfully.",
        _serialize(playlist),
    )

@router.put("/{playlist_id}")
def update_playlist(
    playlist_id: str,
    payload: PlaylistInput,
    db: Session = Depends(get_db),
    user: dict = Depends(current_user),
):
    playlist = _find_accessible(db, playlist_id, user)

    _check_title_free(
        db,
        playlist.owner_id,
        payload.title,
        exclude_id=playlist_id,
    )

    try:
        book = _get_or_create_book(
            db,
            payload.bookTitle,
            payload.bookAuthor,
        )

        playlist.title = payload.title
        playlist.book = book
        playlist.mood = payload.mood
        playlist.intensity = payload.intensity

        songs = [
            song.model_dump()
            for song in payload.songs
        ]

        _replace_playlist_songs(db, playlist, songs)

        db.commit()

        playlist = _find_accessible(db, playlist.id, user)

    except IntegrityError:
        db.rollback()
        raise ApiError(
            409,
            "CONFLICT",
            "A playlist with this title already exists for this user.",
        )

    return ok(
        "Playlist updated successfully.",
        _serialize(playlist),
    )

@router.delete("/{playlist_id}")
def delete_playlist(
    playlist_id: str,
    db: Session = Depends(get_db),
    user: dict = Depends(current_user),
):
    playlist = _find_accessible(db, playlist_id, user)

    db.delete(playlist)
    db.commit()

    return ok("Playlist deleted successfully.", None)