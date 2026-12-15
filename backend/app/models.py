from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from .database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(String(50), primary_key=True, index=True)
    email = Column(String(255), nullable=False, unique=True, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(
        String(20),
        nullable=False,
        default="user",
        server_default="user",
    )
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    playlists = relationship(
        "Playlist",
        back_populates="owner",
        cascade="all, delete-orphan",
    )

class Book(Base):
    __tablename__ = "books"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(150), nullable=False)
    author = Column(String(100), nullable=True)

    playlists = relationship("Playlist", back_populates="book")

class Playlist(Base):
    __tablename__ = "playlists"

    __table_args__ = (
        UniqueConstraint(
            "owner_id",
            "title",
            name="uq_playlists_owner_title",
        ),
    )

    id = Column(String(20), primary_key=True, index=True)
    title = Column(String(100), nullable=False)
    book_id = Column(
        Integer,
        ForeignKey("books.id"),
        nullable=False,
        index=True,
    )
    mood = Column(String(30), nullable=False)
    intensity = Column(Integer, nullable=False, default=50)

    owner_id = Column(
        String(50),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    owner = relationship("User", back_populates="playlists")
    book = relationship("Book", back_populates="playlists")

    playlist_songs = relationship(
        "PlaylistSong",
        back_populates="playlist",
        cascade="all, delete-orphan",
        order_by="PlaylistSong.position",
    )

class Song(Base):
    __tablename__ = "songs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(120), nullable=False)
    artist = Column(String(120), nullable=False)

    __table_args__ = (
        UniqueConstraint(
            "title",
            "artist",
            name="uq_songs_title_artist",
        ),
    )

    playlist_songs = relationship(
        "PlaylistSong",
        back_populates="song",
    )

class PlaylistSong(Base):
    __tablename__ = "playlist_songs"

    id = Column(Integer, primary_key=True, index=True)

    playlist_id = Column(
        String(20),
        ForeignKey("playlists.id", ondelete="CASCADE"),
        nullable=False,
    )
    song_id = Column(
        Integer,
        ForeignKey("songs.id"),
        nullable=False,
    )

    position = Column(Integer, nullable=False)
    reason = Column(String(500), nullable=True)

    __table_args__ = (
        UniqueConstraint(
            "playlist_id",
            "position",
            name="uq_playlist_song_position",
        ),
    )

    playlist = relationship(
        "Playlist",
        back_populates="playlist_songs",
    )
    song = relationship(
        "Song",
        back_populates="playlist_songs",
    )