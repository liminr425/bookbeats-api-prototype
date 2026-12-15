
"""normalize books and songs

Revision ID: ed5d6f1b3785
Revises: 899f2cb22e96
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "ed5d6f1b3785"
down_revision: Union[str, Sequence[str], None] = "899f2cb22e96"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Create books table.
    op.create_table(
        "books",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("title", sa.String(150), nullable=False),
        sa.Column("author", sa.String(100), nullable=True),
    )
    op.create_index("ix_books_id", "books", ["id"])

    # 2. Create songs table.
    op.create_table(
        "songs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("title", sa.String(120), nullable=False),
        sa.Column("artist", sa.String(120), nullable=False),
        sa.UniqueConstraint(
            "title",
            "artist",
            name="uq_songs_title_artist",
        ),
    )
    op.create_index("ix_songs_id", "songs", ["id"])

    # 3. Add book_id temporarily as nullable.
    op.add_column(
        "playlists",
        sa.Column("book_id", sa.Integer(), nullable=True),
    )

    # 4. Create playlist_songs table.
    op.create_table(
        "playlist_songs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "playlist_id",
            sa.String(20),
            sa.ForeignKey("playlists.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "song_id",
            sa.Integer(),
            sa.ForeignKey("songs.id"),
            nullable=False,
        ),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("reason", sa.String(500), nullable=True),
        sa.UniqueConstraint(
            "playlist_id",
            "position",
            name="uq_playlist_song_position",
        ),
    )
    op.create_index(
        "ix_playlist_songs_id",
        "playlist_songs",
        ["id"],
    )

    # 5. Read existing playlists and transfer their book/song data.
    connection = op.get_bind()

    playlists = connection.execute(
        sa.text(
            'SELECT id, "bookTitle", "bookAuthor", songs FROM playlists'
        )
    ).mappings().all()

    song_ids = {}

    for playlist in playlists:
        # Create a book record for this playlist.
        book_result = connection.execute(
            sa.text(
                """
                INSERT INTO books (title, author)
                VALUES (:title, :author)
                RETURNING id
                """
            ),
            {
                "title": playlist["bookTitle"],
                "author": playlist["bookAuthor"],
            },
        )

        book_id = book_result.scalar_one()

        connection.execute(
            sa.text(
                """
                UPDATE playlists
                SET book_id = :book_id
                WHERE id = :playlist_id
                """
            ),
            {
                "book_id": book_id,
                "playlist_id": playlist["id"],
            },
        )

        # Transfer songs from the old JSON column.
        songs = playlist["songs"] or []

        if isinstance(songs, str):
            import json
            songs = json.loads(songs)

        for position, song in enumerate(songs, start=1):
            title = song["title"].strip()
            artist = song["artist"].strip()

            if len(title) > 120 or len(artist) > 120:
                raise ValueError(
                    f"Song exceeds column length in playlist {playlist['id']}"
                )

            song_key = (title.casefold(), artist.casefold())

            if song_key not in song_ids:
                existing_song = connection.execute(
                    sa.text(
                        """
                        SELECT id FROM songs
                        WHERE lower(title) = lower(:title)
                          AND lower(artist) = lower(:artist)
                        """
                    ),
                    {
                        "title": title,
                        "artist": artist,
                    },
                ).first()

                if existing_song:
                    song_id = existing_song[0]
                else:
                    result = connection.execute(
                        sa.text(
                            """
                            INSERT INTO songs (title, artist)
                            VALUES (:title, :artist)
                            RETURNING id
                            """
                        ),
                        {
                            "title": title,
                            "artist": artist,
                        },
                    )
                    song_id = result.scalar_one()

                song_ids[song_key] = song_id

            connection.execute(
                sa.text(
                    """
                    INSERT INTO playlist_songs
                        (playlist_id, song_id, position, reason)
                    VALUES
                        (:playlist_id, :song_id, :position, NULL)
                    """
                ),
                {
                    "playlist_id": playlist["id"],
                    "song_id": song_ids[song_key],
                    "position": position,
                },
            )

    # 6. Make book_id mandatory after transferring the data.
    op.alter_column(
        "playlists",
        "book_id",
        existing_type=sa.Integer(),
        nullable=False,
    )

    op.create_foreign_key(
        "fk_playlists_book_id_books",
        "playlists",
        "books",
        ["book_id"],
        ["id"],
    )
    op.create_index(
        "ix_playlists_book_id",
        "playlists",
        ["book_id"],
    )

    # 7. Rename existing camelCase columns to snake_case.
    op.alter_column(
        "users",
        "createdAt",
        new_column_name="created_at",
    )

    op.alter_column(
        "playlists",
        "ownerId",
        new_column_name="owner_id",
    )
    op.alter_column(
        "playlists",
        "createdAt",
        new_column_name="created_at",
    )
    op.alter_column(
        "playlists",
        "updatedAt",
        new_column_name="updated_at",
    )

    # 8. Rename the owner index.
    op.drop_index(
        "ix_playlists_ownerId",
        table_name="playlists",
    )
    op.create_index(
        "ix_playlists_owner_id",
        "playlists",
        ["owner_id"],
    )

    # 9. Remove old columns after transferring their data.
    op.drop_column("playlists", "bookTitle")
    op.drop_column("playlists", "bookAuthor")
    op.drop_column("playlists", "songs")


def downgrade() -> None:
    raise NotImplementedError(
        "This migration is intentionally forward-only. "
        "Restore the pre-migration database backup to reverse it."
    )