import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel, ConfigDict, Field, model_validator
from google.genai import types

PROJECT_ROOT = Path(__file__).resolve().parents[3]
load_dotenv(PROJECT_ROOT / ".env")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

class SongRecommendation(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        str_strip_whitespace=True,
    )

    title: str = Field(min_length=1, max_length=120)
    artist: str = Field(min_length=1, max_length=120)
    reason: str = Field(min_length=10, max_length=500)

class SoundtrackResponse(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        str_strip_whitespace=True,
    )

    songs: list[SongRecommendation] = Field(
        min_length=10,
        max_length=10,
    )

    overall_explanation: str = Field(
        min_length=10,
        max_length=1000,
    )

    @model_validator(mode="after")
    def validate_unique_songs(self):
        song_ids = [
            (song.title.casefold(), song.artist.casefold())
            for song in self.songs
        ]

        if len(song_ids) != len(set(song_ids)):
            raise ValueError("The soundtrack contains duplicate songs.")

        return self

def generate_soundtrack(
    book_title: str,
    book_author: str,
    mood: str,
    intensity: int,
    book_description: str | None = None,
) -> SoundtrackResponse:

    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is missing from .env")

    client = genai.Client(
    api_key=GEMINI_API_KEY,
    http_options=types.HttpOptions(
        timeout=180000,
    ),
)

    prompt = f"""
    Create a soundtrack inspired by this book:

    Book: {book_title}
    Author: {book_author}
    Description / plot context: {book_description or "Not provided"}
    Mood: {mood}
    Intensity: {intensity}/100

    Recommend exactly 10 real songs.

    Choose songs that fit the book's themes, atmosphere,
    characters, and emotional progression.

    Avoid inventing song titles or artists.
    Do not repeat songs.
    Give a short explanation for each recommendation.
    Explain how the overall soundtrack reflects the book.

    Return only the requested structured response.
    """

    try:
        response = client.interactions.create(
    model=GEMINI_MODEL,
    input=prompt,
    response_format={
        "type": "text",
        "mime_type": "application/json",
        "schema": SoundtrackResponse.model_json_schema(),
    },
    timeout=180,
)

        if not response.output_text:
            raise ValueError("Gemini returned an empty response.")

        return SoundtrackResponse.model_validate_json(
            response.output_text
        )

    finally:
        client.close()