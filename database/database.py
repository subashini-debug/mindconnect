"""
database/database.py
---------------------
Central database connection and session management for MindConnect.

Uses SQLAlchemy so the backend can move from SQLite (default, zero-config)
to PostgreSQL by only changing the DATABASE_URL environment variable.
"""

import os
from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database.models import Base

# ---------------------------------------------------------------------------
# Connection configuration
# ---------------------------------------------------------------------------
# Default: local SQLite file "database.db" in the project root.
# To use PostgreSQL, set DATABASE_URL, e.g.:
#   postgresql+psycopg2://user:password@localhost:5432/mindconnect
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///database.db")

# SQLite needs a special connect arg to allow multi-threaded Streamlit access.
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args, echo=False, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


def init_db():
    """Create all tables if they do not already exist."""
    Base.metadata.create_all(bind=engine)


@contextmanager
def get_session():
    """Context-managed database session.

    Usage:
        with get_session() as session:
            session.query(User).all()
    """
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def get_db():
    """Return a plain session (caller is responsible for closing it).
    Convenient for Streamlit pages that keep a session open across widgets
    within a single script run."""
    return SessionLocal()
