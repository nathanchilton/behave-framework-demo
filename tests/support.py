"""Run behave against a throwaway copy of this project and local servers."""

import contextlib
import os
import shutil
import subprocess
import sys
import tempfile
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


@contextlib.contextmanager
def serve(handler):
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()


def run_behave(feature, *args, env=None, extra_steps=""):
    """Run `feature` (Gherkin text) using the project's own hooks and steps."""
    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp)
        ignore = shutil.ignore_patterns("__pycache__", "*.feature", "the_starwars_api")
        for name in ("features", "framework", "pages"):
            shutil.copytree(ROOT / name, project / name, ignore=ignore)
        for name in ("behave.ini", "index.html"):
            shutil.copy(ROOT / name, project / name)
        (project / "features" / "temp.feature").write_text(feature)
        if extra_steps:
            (project / "features" / "steps" / "temp_steps.py").write_text(extra_steps)
        return subprocess.run(
            [sys.executable, "-m", "behave", "--no-color", *args],
            cwd=project,
            env={**os.environ, **(env or {})},
            capture_output=True,
            text=True,
            timeout=60,
        )
