import sys
import tempfile
import unittest
from http.server import BaseHTTPRequestHandler

from tests.support import run_behave, serve


class Ok(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()

    def log_message(self, *args):
        pass


class BrowserLaunchTests(unittest.TestCase):
    def setUp(self):
        # With no browsers installed here, any attempt to launch one fails.
        empty = tempfile.TemporaryDirectory()
        self.addCleanup(empty.cleanup)
        self.no_browsers = {"PLAYWRIGHT_BROWSERS_PATH": empty.name}

    def test_api_scenarios_launch_no_browser(self):
        with serve(Ok) as url:
            run = run_behave(
                f'Feature: api\n  Scenario: get\n    * url "{url}"\n'
                "    * method GET\n    * status 200\n",
                env=self.no_browsers,
            )
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)

    def test_ui_scenarios_do_launch_one(self):
        run = run_behave(
            "@ui\nFeature: ui\n  Scenario: open\n    * print 1\n",
            env=self.no_browsers,
        )
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("Executable doesn't exist", run.stdout + run.stderr)


class BrowserOptionTests(unittest.TestCase):
    FEATURE = "@ui\nFeature: ui\n  Scenario: open\n    * print 1\n"

    def test_headless_by_default_without_a_display(self):
        run = run_behave(self.FEATURE, env={"DISPLAY": ""})
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)

    @unittest.skipUnless(sys.platform.startswith("linux"), "needs a missing display")
    def test_headless_can_be_turned_off(self):
        run = run_behave(self.FEATURE, "-D", "headless=false", env={"DISPLAY": ""})
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("headed browser", run.stdout + run.stderr)

    def test_unknown_browser_is_reported(self):
        run = run_behave(self.FEATURE, "-D", "browser=netscape")
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("Unsupported browser 'netscape'", run.stdout + run.stderr)
