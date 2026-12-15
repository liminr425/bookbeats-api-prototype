from typing import Optional
from uuid import uuid4

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..auth import current_user
from ..database import get_db
from ..errors import ApiError, ok
from ..models import Playlist, User
from ..schemas import Mood, PlaylistInput, GeneratePlaylistInput
from ..services.gemini import generate_soundtrack

router = APIRouter(prefix="/api/v1/playlists", tags=["playlists"])

def _serialize(playlist: Playlist) -> dict:
    def format_date(value):
        return value.isoformat().replace("+00:00", "Z")

    return {
        "id": playlist.id,
        "title": playlist.title,
        "bookTitle": playlist.bookTitle,
        "bookAuthor": playlist.bookAuthor,
        "mood": playlist.mood,
        "intensity": playlist.intensity,
        "songs": playlist.songs,
        "ownerId": playlist.ownerId,
        "createdAt": format_date(playlist.createdAt),
        "updatedAt": format_date(playlist.updatedAt),
    }

def _find_accessible(
    db: Session, playlist_id: str, user: dict
) -> Playlist:
    playlist = db.query(Playlist).filter(
        Playlist.id == playlist_id
    ).first()

    if (
        playlist is None
        or (
            user["role"] != "admin"
            and playlist.ownerId != user["id"]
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
        Playlist.ownerId == owner_id,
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
        query = query.filter(Playlist.ownerId == user["id"])
    elif ownerId is not None:
        query = query.filter(Playlist.ownerId == ownerId)

    if mood is not None:
        query = query.filter(Playlist.mood == mood)

    if q is not None:
        search = f"%{q}%"
        query = query.filter(
            or_(
                Playlist.title.ilike(search),
                Playlist.bookTitle.ilike(search),
            )
        )

    total = query.count()
    start = (page - 1) * perPage

    items = (
        query.order_by(Playlist.createdAt.desc())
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
    _check_title_free(
        db,
        user["id"],
        payload.title,
    )
    try:
        generated = generate_soundtrack(
            book_title=payload.bookTitle,
            book_author=payload.bookAuthor or "Unknown",
            mood=payload.mood,
            intensity=payload.intensity,
        )
    except Exception:
        raise ApiError(
            503,
            "AI_SERVICE_UNAVAILABLE",
            "Soundtrack generation is temporarily unavailable. Please try again.",
        )

    songs = [
        {
            "title": song.title,
            "artist": song.artist,
        }
        for song in generated.songs
    ]

    playlist = Playlist(
        id=f"pl_{uuid4().hex[:16]}",
        title=payload.title,
        bookTitle=payload.bookTitle,
        bookAuthor=payload.bookAuthor,
        mood=payload.mood,
        intensity=payload.intensity,
        songs=songs,
        ownerId=user["id"],
    )

    db.add(playlist)

    try:
        db.commit()
        db.refresh(playlist)
    except IntegrityError:
        db.rollback()
        raise ApiError(
            409,
            "CONFLICT",
            "A playlist with this title already exists for this user.",
        )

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
    owner = db.query(User).filter(
        User.id == user["id"]
    ).first()

    if owner is None:
        raise ApiError(
            401,
            "UNAUTHORIZED",
            "The authenticated user does not exist in the database.",
        )

    data = payload.model_dump()
    _check_title_free(db, user["id"], data["title"])

    playlist = Playlist(
        id=f"pl_{uuid4().hex[:16]}",
        **data,
        ownerId=user["id"],
    )

    db.add(playlist)

    try:
        db.commit()
        db.refresh(playlist)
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
    data = payload.model_dump()

    _check_title_free(
        db,
        playlist.ownerId,
        data["title"],
        exclude_id=playlist_id,
    )

    for field, value in data.items():
        setattr(playlist, field, value)

    try:
        db.commit()
        db.refresh(playlist)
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