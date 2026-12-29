import time
import unittest
from http.server import BaseHTTPRequestHandler

from tests.support import run_behave, serve


class Server(BaseHTTPRequestHandler):
    received = []

    def reply(self):
        length = int(self.headers.get("Content-Length", 0))
        Server.received.append(
            (self.command, self.path, self.rfile.read(length).decode())
        )
        if self.path == "/slow":
            time.sleep(3)
        try:
            self.send_response(302 if self.path == "/redirect" else 200)
            self.send_header("Location", "/ok")
            self.send_header("Content-Length", "0")
            self.end_headers()
        except OSError:
            pass  # the client gave up

    do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = reply

    def log_message(self, *args):
        pass


class RequestTests(unittest.TestCase):
    def setUp(self):
        Server.received = []

    def run_method(self, method, path="/ok", *args, body=None, status="200"):
        with serve(Server) as url:
            feature = f'Feature: api\n  Scenario: call\n    * url "{url}{path}"\n'
            if body:
                feature += f'    * request\n      """\n      {body}\n      """\n'
            feature += f"    * method {method}\n    * status {status}\n"
            run = run_behave(feature, *args)
        return run, run.stdout + run.stderr

    def test_unresponsive_server_times_out(self):
        run, output = self.run_method("GET", "/slow", "-D", "request_timeout=0.5")
        self.assertNotEqual(run.returncode, 0, output)
        self.assertIn("ReadTimeout", output)

    def test_unsupported_method_is_named(self):
        run, output = self.run_method("FETCH")
        self.assertNotEqual(run.returncode, 0, output)
        self.assertIn("ValueError: A method of FETCH is not supported.", output)
        self.assertEqual(Server.received, [])

    def test_supported_methods_send_the_body_except_get(self):
        for method in ("get", "POST", "PUT", "PATCH", "DELETE"):
            with self.subTest(method=method):
                Server.received = []
                run, output = self.run_method(method, body='{"a": 1}')
                self.assertEqual(run.returncode, 0, output)
                body = "" if method == "get" else '{"a": 1}'
                self.assertEqual(Server.received, [(method.upper(), "/ok", body)])

    def test_only_post_does_not_follow_redirects(self):
        for method, status in (("POST", "302"), ("GET", "200"), ("PUT", "200")):
            with self.subTest(method=method):
                run, output = self.run_method(method, "/redirect", status=status)
                self.assertEqual(run.returncode, 0, output)
