from contextlib import contextmanager
from pathlib import Path

from sqlalchemy import ForeignKey, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

DB_PATH = Path(__file__).with_name("telecom.db")
engine = create_engine(f"sqlite:///{DB_PATH}")


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    remaining_mb: Mapped[int]


class UsageEvent(Base):
    __tablename__ = "usage_events"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), primary_key=True)
    event_id: Mapped[str] = mapped_column(primary_key=True)
    mb: Mapped[int]


@event.listens_for(engine, "connect")
def enable_foreign_keys(connection, _):
    connection.execute("PRAGMA foreign_keys = ON")


@contextmanager
def write_session():
    with Session(engine) as db, db.begin():
        # SQLite резервирует запись до чтения баланса, чтобы избежать двойного списания.
        db.connection().exec_driver_sql("BEGIN IMMEDIATE")
        yield db
