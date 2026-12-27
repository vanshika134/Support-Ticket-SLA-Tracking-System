
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.models.user import User
from app.models.ticket import Ticket
from app.models.comment import Comment
from app.models.ticket_event import TicketEvent
from app.models.notification import Notification
from app.services.security import hash_password, create_access_token
from app.main import app


@pytest.fixture
def test_db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
    )

    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture
def client(test_db):
    def override_get_db():
        try:
            yield test_db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def test_users(test_db):
    users = {}

    user_details = [
        ("Test Admin", "admin@test.com", "Administrator"),
        ("Test Agent", "agent@test.com", "Support Agent"),
        ("Test Employee", "employee@test.com", "Employee"),
        ("Other Employee", "other@test.com", "Employee")
    ]

    for name, email, role in user_details:
        user = User(
            name=name,
            email=email,
            role=role,
            hashed_password=hash_password("TestPassword123"),
            is_active=True
        )
        test_db.add(user)
        test_db.flush()
        users[role + "_" + email] = user

    test_db.commit()
    return users


@pytest.fixture
def auth_headers():
    def make_headers(email):
        token = create_access_token({"sub": email})
        return {"Authorization": f"Bearer {token}"}

    return make_headers
