import unittest
from http.server import BaseHTTPRequestHandler

from tests.support import run_behave, serve

# Like the real page, but the total only appears a moment after the click
SLOW_PAGE = b"""<!DOCTYPE html>
<form id="gettotal"><input id="sum1"><input id="sum2"><button type="button"
onclick="setTimeout(() => displayvalue.textContent = +sum1.value + +sum2.value, 500)"
>Get Total</button></form><span id="displayvalue"></span>
"""

USE_URL = """import os
from pages.addition_form_playwright import EasyAdditionForm

EasyAdditionForm.URL = os.environ["FORM_URL"]
"""


class SlowPage(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(SLOW_PAGE)

    def log_message(self, *args):
        pass


class DelayedResultTests(unittest.TestCase):
    def test_both_result_steps_wait_for_the_total(self):
        for step in ("I will see their sum", 'I will see their sum: "42"'):
            with self.subTest(step=step), serve(SlowPage) as url:
                run = run_behave(
                    "@ui\nFeature: form\n  Scenario: slow\n"
                    "    Given I am on the Basic First Form Demo Page\n"
                    "    When I enter numbers into the 'a' and 'b' input fields"
                    " and click the 'Get Total' button\n"
                    "    And I click the 'Get Total' button\n"
                    f"    Then {step}\n",
                    env={"FORM_URL": url},
                    extra_steps=USE_URL,
                )
                self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
