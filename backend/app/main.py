from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .errors import register_handlers
from .routes import auth, playlists, greeting, books

app = FastAPI(title="BookBeats API", version="v1")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_handlers(app)

app.include_router(greeting.router)
app.include_router(auth.router)
app.include_router(playlists.router)
app.include_router(books.router)
