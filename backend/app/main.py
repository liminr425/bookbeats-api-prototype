from fastapi import FastAPI
from .errors import register_handlers
from .routes import auth, playlists, greeting, books

app = FastAPI(title="BookBeats API", version="v1")

register_handlers(app)

app.include_router(greeting.router)
app.include_router(auth.router)
app.include_router(playlists.router)
app.include_router(books.router)