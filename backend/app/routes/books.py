import os
from pathlib import Path

import httpx
from dotenv import load_dotenv
from fastapi import APIRouter, Depends, Query

from ..auth import current_user
from ..errors import ApiError, ok

PROJECT_ROOT = Path(__file__).resolve().parents[3]
load_dotenv(PROJECT_ROOT / ".env")

GOOGLE_BOOKS_API_KEY = os.getenv("GOOGLE_BOOKS_API_KEY")

router = APIRouter(
    prefix="/api/v1/books",
    tags=["Books"],
)

@router.get("/search")
def search_books(
    q: str = Query(..., min_length=2, max_length=100),
    user: dict = Depends(current_user),
):
    if not GOOGLE_BOOKS_API_KEY:
        raise ApiError(
            503,
            "BOOK_SEARCH_NOT_CONFIGURED",
            "Google Books API key is missing from the .env file.",
        )

    try:
        response = httpx.get(
            "https://www.googleapis.com/books/v1/volumes",
            params={
                "q": q,
                "maxResults": 10,
                "printType": "books",
                "key": GOOGLE_BOOKS_API_KEY,
            },
            timeout=10.0,
        )

        response.raise_for_status()

    except httpx.TimeoutException:
        raise ApiError(
            503,
            "BOOK_SEARCH_TIMEOUT",
            "Book search timed out. Please try again.",
        )

    except httpx.HTTPStatusError as exc:
        print(
            "Google Books HTTP error:",
            exc.response.status_code,
            exc.response.text[:1000],
        )

        if exc.response.status_code == 429:
            raise ApiError(
                503,
                "BOOK_SEARCH_QUOTA_EXCEEDED",
                "Google Books daily quota has been exceeded.",
            )

        raise ApiError(
            503,
            "BOOK_SEARCH_UNAVAILABLE",
            "Google Books is currently unavailable.",
        )

    except httpx.RequestError as exc:
        print("Google Books connection error:", repr(exc))

        raise ApiError(
            503,
            "BOOK_SEARCH_UNAVAILABLE",
            "Could not connect to Google Books.",
        )

    try:
        result = response.json()
    except ValueError:
        raise ApiError(
            502,
            "BOOK_SEARCH_INVALID_RESPONSE",
            "Google Books returned an invalid response.",
        )

    books = []

    for item in result.get("items", []):
        info = item.get("volumeInfo", {})
        image_links = info.get("imageLinks", {})

        thumbnail = (
            image_links.get("thumbnail")
            or image_links.get("smallThumbnail")
        )

        if thumbnail:
            thumbnail = thumbnail.replace("http://", "https://", 1)

        books.append({
            "id": item.get("id"),
            "title": info.get("title", "Unknown title"),
            "authors": info.get("authors", []),
            "publisher": info.get("publisher"),
            "publishedDate": info.get("publishedDate"),
            "description": info.get("description"),
            "thumbnail": thumbnail,
            "previewLink": info.get("previewLink"),
        })

    return ok(
        "Books retrieved successfully.",
        {
            "query": q,
            "totalItems": result.get("totalItems", 0),
            "books": books,
        },
    )