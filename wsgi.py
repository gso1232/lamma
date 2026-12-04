"""The door a web host uses: it imports `app` from here. On your own computer use run.py."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

from lamma import create_app  # noqa: E402

app = create_app()
