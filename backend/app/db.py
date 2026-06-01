from collections.abc import Generator

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import get_settings


class Base(DeclarativeBase):
    pass


settings = get_settings()
connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
engine = create_engine(settings.database_url, future=True, echo=False, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    from app import models  # noqa: F401

    Base.metadata.create_all(bind=engine)
    _ensure_runtime_columns()


def _ensure_runtime_columns() -> None:
    inspector = inspect(engine)
    existing_columns = {
        table_name: {column["name"] for column in inspector.get_columns(table_name)}
        for table_name in ("fundamentals", "factor_scores")
        if inspector.has_table(table_name)
    }
    required_columns = {
        "fundamentals": {
            "total_assets": "ALTER TABLE fundamentals ADD COLUMN total_assets FLOAT",
            "total_liabilities": "ALTER TABLE fundamentals ADD COLUMN total_liabilities FLOAT",
        },
        "factor_scores": {
            "liabilities_to_assets": "ALTER TABLE factor_scores ADD COLUMN liabilities_to_assets FLOAT",
        },
    }

    with engine.begin() as connection:
        for table_name, additions in required_columns.items():
            current = existing_columns.get(table_name, set())
            for column_name, ddl in additions.items():
                if column_name not in current:
                    connection.execute(text(ddl))
