import os
import secrets
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

from .errors import register_handlers
from .routes import auth, playlists, greeting, books
from .monitoring import monitor_request_errors

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

app = FastAPI(title="BookBeats API", version="v1")

app.middleware("http")(monitor_request_errors)

@app.get("/metrics", include_in_schema=False)
async def metrics():
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST,
    )

@app.post("/api/v1/monitoring/demo-alert")
async def send_demo_alert(
    x_demo_alert_key: str = Header(default="")
):
    expected_key = os.getenv("MONITORING_DEMO_KEY", "")

    if not expected_key or not secrets.compare_digest(
        x_demo_alert_key, expected_key
    ):
        raise HTTPException(
            status_code=403,
            detail="Forbidden"
        )

    raise HTTPException(
        status_code=500,
        detail="Simulated server error for monitoring test"
    )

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