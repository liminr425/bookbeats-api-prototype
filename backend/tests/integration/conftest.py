import os
from pathlib import Path

import pytest
from dotenv import load_dotenv
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

from app.auth import create_access_token
from app.database import Base, get_db
from app.main import app
from app.models import User


PROJECT_ROOT = Path(__file__).resolve().parents[3]
load_dotenv(PROJECT_ROOT / ".env")


@pytest.fixture(scope="session")
def pg_engine():
    database_url = os.getenv("BOOKBEATS_TEST_DATABASE_URL")

    if not database_url:
        raise RuntimeError(
            "BOOKBEATS_TEST_DATABASE_URL is missing from .env"
        )

    parsed_url = make_url(database_url)

    if parsed_url.database != "bookbeats_test":
        raise RuntimeError(
            "Integration tests must use the bookbeats_test database."
        )

    engine = create_engine(database_url, pool_pre_ping=True)

    yield engine

    engine.dispose()


@pytest.fixture
def pg_session(pg_engine):
    connection = pg_engine.connect()
    transaction = connection.begin()

    TestingSessionLocal = sessionmaker(
        bind=connection,
        autoflush=False,
        autocommit=False,
        join_transaction_mode="create_savepoint",
    )

    db = TestingSessionLocal()

    users = [
        User(
            id="user-a",
            email="user-a@test.local",
            password_hash="test-only-hash",
            role="user",
        ),
        User(
            id="user-b",
            email="user-b@test.local",
            password_hash="test-only-hash",
            role="user",
        ),
        User(
            id="admin",
            email="admin@test.local",
            password_hash="test-only-hash",
            role="admin",
        ),
    ]

    db.add_all(users)
    db.commit()

    yield db

    db.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def client(pg_session):
    def override_get_db():
        yield pg_session

    previous_overrides = app.dependency_overrides.copy()
    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    app.dependency_overrides.update(previous_overrides)


@pytest.fixture
def user_headers(pg_session):
    user = pg_session.query(User).filter_by(id="user-a").one()
    token = create_access_token(user)

    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def other_user_headers(pg_session):
    user = pg_session.query(User).filter_by(id="user-b").one()
    token = create_access_token(user)

    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def admin_headers(pg_session):
    user = pg_session.query(User).filter_by(id="admin").one()
    token = create_access_token(user)

    return {"Authorization": f"Bearer {token}"}