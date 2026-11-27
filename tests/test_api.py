import contextlib
import http.server
import io
import json
import runpy
import threading
import unittest
import urllib.error
import urllib.request
from unittest.mock import patch

import api


class GameApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = http.server.HTTPServer(("127.0.0.1", 0), api.GameRequestHandler)
        cls.server_thread = threading.Thread(target=cls.server.serve_forever)
        cls.server_thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.server_thread.join()

    def post(self, path, body=None):
        data = None if body is None else body
        request = urllib.request.Request(
            f"{self.base_url}{path}",
            data=data,
            method="POST",
            headers={"Content-Type": "application/json"},
        )
        try:
            response = urllib.request.urlopen(request)
        except urllib.error.HTTPError as error:
            response = error
        with response:
            return response.status, json.loads(response.read())

    def get(self, path):
        request = urllib.request.Request(f"{self.base_url}{path}", method="GET")
        try:
            response = urllib.request.urlopen(request)
        except urllib.error.HTTPError as error:
            response = error
        with response:
            return response.status, response.headers, response.read()

    def test_homepage_serves_five_choice_buttons(self):
        status, headers, body = self.get("/")

        self.assertEqual(status, 200)
        self.assertIn("text/html", headers["Content-Type"])
        for choice in ("Rock", "Paper", "Scissors", "Lizard", "Spock"):
            self.assertIn(f"Choose {choice}".encode(), body)
        self.assertIn(b'id="computer-icon"', body)
        self.assertIn(b'computerIcon.textContent = icons[body.computer]', body)
        self.assertIn(b'src="/rules-diagram.jpg"', body)
        self.assertIn(b'fetch("/play"', body)

    def test_rules_diagram_is_served_as_jpeg(self):
        status, headers, body = self.get("/rules-diagram.jpg")

        self.assertEqual(status, 200)
        self.assertIn("image/jpeg", headers["Content-Type"])
        self.assertTrue(body.startswith(b"\xff\xd8"))
        self.assertTrue(body.endswith(b"\xff\xd9"))

    def test_unknown_page_returns_not_found(self):
        status, headers, body = self.get("/not-found")

        self.assertEqual(status, 404)
        self.assertIn("application/json", headers["Content-Type"])
        self.assertEqual(json.loads(body), {"error": "Page not found."})

    def test_choice_path_returns_game_result(self):
        with patch.object(api.random, "choice", return_value="scissors"):
            status, body = self.post("/rock")

        self.assertEqual(status, 200)
        self.assertEqual(
            body,
            {"player": "rock", "computer": "scissors", "result": "win"},
        )

    def test_json_play_route_normalizes_choice_and_reports_loss(self):
        with patch.object(api.random, "choice", return_value="paper"):
            status, body = self.post("/play", b'{"choice": " ROCK "}')

        self.assertEqual(status, 200)
        self.assertEqual(
            body,
            {"player": "rock", "computer": "paper", "result": "loss"},
        )

    def test_json_play_route_reports_tie(self):
        with patch.object(api.random, "choice", return_value="spock"):
            status, body = self.post("/play", b'{"choice": "spock"}')

        self.assertEqual(status, 200)
        self.assertEqual(body["result"], "tie")

    def test_invalid_json_returns_bad_request(self):
        status, body = self.post("/play", b"{")

        self.assertEqual(status, 400)
        self.assertIn("valid JSON", body["error"])

    def test_missing_or_non_string_choice_returns_bad_request(self):
        for payload in (b"[]", b"{}", b'{"choice": 3}'):
            with self.subTest(payload=payload):
                status, body = self.post("/play", payload)
                self.assertEqual(status, 400)
                self.assertIn("string 'choice'", body["error"])

    def test_unknown_choice_and_route_return_errors(self):
        status, body = self.post("/play", b'{"choice": "dragon"}')
        self.assertEqual(status, 400)
        self.assertIn("Choice must be one of", body["error"])

        status, body = self.post("/unknown")
        self.assertEqual(status, 404)
        self.assertIn("POST /<choice>", body["error"])

    def test_api_module_entry_point_closes_server(self):
        for serve_error in (None, KeyboardInterrupt):
            with self.subTest(serve_error=serve_error):
                output = io.StringIO()
                with (
                    patch("sys.argv", ["api.py", "--host", "127.0.0.1", "--port", "0"]),
                    patch.object(http.server.HTTPServer, "serve_forever", side_effect=serve_error),
                    contextlib.redirect_stdout(output),
                ):
                    runpy.run_module("api", run_name="__main__")

                self.assertIn("Serving the game API", output.getvalue())
                if serve_error is KeyboardInterrupt:
                    self.assertIn("Stopping the game API.", output.getvalue())


if __name__ == "__main__":
    unittest.main()
