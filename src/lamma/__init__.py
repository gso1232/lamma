"""Lamma: every club, every seat, one place. Team 12, SET 312 Agile Software Engineering."""

import os

import click
from flask import Flask

from . import auth, ui
from .db import close_db, connect, today
from .pg import is_address
from .seed import seed, seeded_for

# the folder that holds src/: the database file goes in <project>/instance/
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def create_app(config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("LAMMA_SECRET", "dev-only-not-a-secret"),
        # a file on a laptop; on a web host, the Postgres address the host provides
        DATABASE=(os.environ.get("LAMMA_DATABASE") or os.environ.get("DATABASE_URL") or os.environ.get("POSTGRES_URL")
                  or os.path.join(PROJECT_ROOT, "instance", "lamma.sqlite")),
        TODAY=os.environ.get("LAMMA_TODAY"),               # fix "today" for a demo or a test; empty = the real date
        DEMO_TOOLS=os.environ.get("LAMMA_DEMO", "1") == "1",  # the "Demo" panel: switch test account, reset test data
        CSRF=True,
    )
    app.config.update(config or {})
    on_postgres = is_address(app.config["DATABASE"])
    if not on_postgres:
        os.makedirs(os.path.dirname(app.config["DATABASE"]), exist_ok=True)

    app.teardown_appcontext(close_db)
    app.before_request(auth.load_user)
    app.before_request(auth.check_csrf)
    ui.register(app)
    app.jinja_env.globals["csrf_token"] = auth.csrf_token

    from .views import pages
    app.register_blueprint(pages)

    def fill_database():
        with app.app_context():
            db = connect(app.config["DATABASE"])
            seed(db, today())
            db.close()

    @app.cli.command("seed")
    def seed_command():
        """Empty the database and load the test week again."""
        fill_database()
        click.echo("Test data loaded.")

    def test_week_is_stale():
        """True when the test week was loaded on an earlier day, so its events would look finished."""
        with app.app_context():
            db = connect(app.config["DATABASE"])
            loaded_for = seeded_for(db)
            db.close()
            return loaded_for != today()

    app.fill_database = fill_database
    # First start: load the test week. In demo mode, load it again each new day so it always starts today.
    empty = test_week_is_stale() if on_postgres else not os.path.exists(app.config["DATABASE"])
    if empty or (app.config["DEMO_TOOLS"] and test_week_is_stale()):
        fill_database()
    return app
