from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from src.config import settings

connect_args = {}
if settings.SUPABASE_DB_URL.startswith("sqlite"):
    connect_args["check_same_thread"] = False

is_postgres = not settings.SUPABASE_DB_URL.startswith("sqlite")

engine = create_engine(
    settings.SUPABASE_DB_URL,
    connect_args=connect_args,
    pool_pre_ping=True,
    pool_recycle=300,
    pool_size=5 if is_postgres else 1,
    max_overflow=10 if is_postgres else 0,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
