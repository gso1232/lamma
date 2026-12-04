"""Run by the web host before it publishes: copy the CSS, scripts, fonts and photos to public/static,
so they are served from the host's CDN at the same /static/... addresses the pages already use."""

import shutil
from pathlib import Path

here = Path(__file__).parent
target = here / "public" / "static"
shutil.rmtree(target, ignore_errors=True)
shutil.copytree(here / "src" / "lamma" / "static", target)
print("copied", sum(1 for f in target.rglob("*") if f.is_file()), "static files to public/static")
