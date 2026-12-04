"""The database connection: one per request, opened on first use and closed at the end.

On a laptop it is one SQLite file. On a web host it is a Postgres database (see pg.py).
"""

import os
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime
from pathlib import Path

from flask import current_app, g

from .pg import Postgres, is_address

SCHEMA = Path(__file__).with_name("schema.sql")


def connect(path):
    """Open a connection. Autocommit mode: writes that must be atomic use transaction()."""
    if is_address(path):
        return Postgres(path)
    db = sqlite3.connect(path, timeout=10, isolation_level=None)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db


@contextmanager
def transaction(db):
    """Run a block as one write transaction.

    BEGIN IMMEDIATE takes the write lock at the start, so two students who reserve the
    last seat at the same moment are handled one after the other, never both at once.
    """
    db.execute("BEGIN IMMEDIATE")
    try:
        yield db
    except BaseException:
        db.execute("ROLLBACK")
        raise
    else:
        db.execute("COMMIT")


def create_tables(db):
    db.executescript(SCHEMA.read_text(encoding="utf-8"))


def get_db():
    if "db" not in g:
        g.db = connect(current_app.config["DATABASE"])
    return g.db


def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def today():
    """Today's date as "YYYY-MM-DD". Tests fix it through the TODAY setting."""
    if current_app.config.get("TODAY"):
        return current_app.config["TODAY"]
    if os.environ.get("VERCEL"):   # the host's clock runs on UTC; the campus is in Cairo
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo("Africa/Cairo")).date().isoformat()
    return date.today().isoformat()
