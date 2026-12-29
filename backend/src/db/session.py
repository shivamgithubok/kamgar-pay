from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from src.core.config import settings


engine_kwargs: dict = {
    "connect_args": settings.sqlite_connect_args,
    "pool_pre_ping": True,
}
if not settings.is_sqlite:
    engine_kwargs.update({"pool_size": 2, "max_overflow": 2})

engine = create_engine(settings.database_url, **engine_kwargs)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
