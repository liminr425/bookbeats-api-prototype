from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .errors import register_handlers
from .routes import auth, playlists, greeting, books

app = FastAPI(title="BookBeats API", version="v1")

<<<<<<< HEAD
from fastapi.middleware.cors import CORSMiddleware

=======
>>>>>>> f1daa90eae31c7b166df130300fd6fc98c69a6de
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
