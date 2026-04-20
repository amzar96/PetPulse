from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from src.dependencies import get_current_user
from src.domains.users.models import User
from src.main import app
from src.shared.models.base import Base
from src.shared.models.enums import UserRole
from src.utils.db import get_db

# Import all models so Base.metadata knows about them
from src.domains.bookings import models as _bookings  # noqa: F401
from src.domains.pets import models as _pets  # noqa: F401
from src.domains.services import models as _services  # noqa: F401
from src.domains.tasks import models as _tasks  # noqa: F401
from src.domains.users import models as _users  # noqa: F401

TEST_DB_URL = "sqlite:///:memory:"
engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="session", autouse=True)
def create_tables() -> Generator[None]:
    # SQLite doesn't support schemas, so remove schema for test tables
    for table in Base.metadata.tables.values():
        table.schema = None
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db() -> Generator[Session]:
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.rollback()
        session.close()


@pytest.fixture
def test_user(db: Session) -> Generator[User]:
    user = User(email="owner@example.com", full_name="Test Owner", role=UserRole.OWNER)
    db.add(user)
    db.commit()
    db.refresh(user)
    yield user
    db.query(User).filter(User.id == user.id).delete()
    db.commit()


@pytest.fixture
def test_sitter(db: Session) -> Generator[User]:
    user = User(email="sitter@example.com", full_name="Test Sitter", role=UserRole.SITTER)
    db.add(user)
    db.commit()
    db.refresh(user)
    yield user
    db.query(User).filter(User.id == user.id).delete()
    db.commit()


@pytest.fixture
def client(db: Session, test_user: User) -> Generator[TestClient]:
    def override_get_db() -> Generator[Session]:
        yield db

    def override_get_current_user() -> User:
        return test_user

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = override_get_current_user

    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()
