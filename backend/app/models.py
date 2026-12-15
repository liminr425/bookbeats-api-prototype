from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Integer,
    JSON,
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
    createdAt = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    playlists = relationship(
        "Playlist",
        back_populates="owner",
        cascade="all, delete-orphan",
    )

class Playlist(Base):
    __tablename__ = "playlists"

    __table_args__ = (
        UniqueConstraint(
            "ownerId",
            "title",
            name="uq_playlists_owner_title",
        ),
    )

    id = Column(String(20), primary_key=True, index=True)
    title = Column(String(100), nullable=False)
    bookTitle = Column(String(150), nullable=False)
    bookAuthor = Column(String(100), nullable=True)
    mood = Column(String(30), nullable=False)
    intensity = Column(Integer, nullable=False, default=50)
    songs = Column(JSON, nullable=False)

    ownerId = Column(
        String(50),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    createdAt = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    updatedAt = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    owner = relationship("User", back_populates="playlists")