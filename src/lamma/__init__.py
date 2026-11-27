"""Lamma: every club, every seat, one place. Team 12, SET 312 Agile Software Engineering."""

import os

import click
from flask import Flask

from . import auth, ui
from .db import close_db, connect, today
from .seed import seed


def create_app(config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("LAMMA_SECRET", "dev-only-not-a-secret"),
        DATABASE=os.path.join(app.instance_path, "lamma.sqlite"),
        TODAY=os.environ.get("LAMMA_TODAY"),               # fix "today" for a demo or a test; empty = the real date
        DEMO_TOOLS=os.environ.get("LAMMA_DEMO", "1") == "1",  # the "Demo" panel: switch test account, reset test data
        CSRF=True,
    )
    app.config.update(config or {})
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

    app.fill_database = fill_database
    if not os.path.exists(app.config["DATABASE"]):
        fill_database()
    return app
