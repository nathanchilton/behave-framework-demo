import unittest

from tests.support import ROOT, run_behave


class LocalPageTests(unittest.TestCase):
    def test_form_scenarios_use_the_copy_in_this_repo(self):
        feature = (ROOT / "features" / "easy-addition-form.feature").read_text()
        feature += (
            "\n    Scenario: where\n        * print context.page.url\n"
        )
        run = run_behave(feature, "--no-capture")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertRegex(run.stdout, r"http://127\.0\.0\.1:\d+/addition_form\.html")
