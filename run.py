"""Start Lamma on this computer.

    python run.py            then open http://localhost:5000
    python run.py 8080       to use another port

The first start creates instance/lamma.sqlite and fills it with the test week.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

from lamma import create_app  # noqa: E402

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
    app = create_app()
    app.config["TEMPLATES_AUTO_RELOAD"] = True
    app.jinja_env.auto_reload = True  # an edited template shows on the next refresh, no restart
    app.run(port=port)
