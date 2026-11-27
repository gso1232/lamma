"""behave set-up: let the steps import the app, and give every scenario an empty database."""

import os
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from lamma.db import connect, create_tables  # noqa: E402

TODAY = "2026-12-01"
EVENT_DAY = "2026-12-03"


def before_scenario(context, scenario):
    context.folder = tempfile.mkdtemp()
    context.db = connect(os.path.join(context.folder, "scenario.sqlite"))
    create_tables(context.db)
    context.db.execute(
        "INSERT INTO clubs (id, name, short, tagline, kind, room, color, blurb) "
        "VALUES ('robotics', 'Robotics Club', 'Robotics', 'Things that move', 'Engineering', 'Lab 3', 1, '')"
    )
    context.today = TODAY
    context.event_day = EVENT_DAY
    context.students = {}
    context.events = {}
    context.event = None        # the event the scenario is talking about
    context.error = None        # the message of the last refused action
    context.form_errors = {}


def after_scenario(context, scenario):
    context.db.close()
    shutil.rmtree(context.folder, ignore_errors=True)
