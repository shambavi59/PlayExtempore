"""SQLAlchemy engine and session management."""

from pathlib import Path
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings

BACKEND_ROOT = Path(__file__).resolve().parents[2]


def _resolve_database_url(raw_url: str) -> str:
    if raw_url.startswith("sqlite:///./"):
        rel = raw_url.replace("sqlite:///./", "", 1)
        return f"sqlite:///{(BACKEND_ROOT / rel).as_posix()}"
    return raw_url


resolved_url = _resolve_database_url(settings.database_url)
connect_args = {"check_same_thread": False} if resolved_url.startswith("sqlite") else {}

engine = create_engine(resolved_url, connect_args=connect_args, future=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
