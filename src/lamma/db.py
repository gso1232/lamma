"""The SQLite connection: one per request, opened on first use and closed at the end."""

import sqlite3
from contextlib import contextmanager
from datetime import date
from pathlib import Path

from flask import current_app, g

SCHEMA = Path(__file__).with_name("schema.sql")


def connect(path):
    """Open a connection. Autocommit mode: writes that must be atomic use transaction()."""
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
    return current_app.config.get("TODAY") or date.today().isoformat()
