import argparse
import json
import random
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from main import CHOICES, determine_winner


class GameRequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        if path in ("/", "/index.html"):
            file_path = Path(__file__).with_name("index.html")
            content_type = "text/html; charset=utf-8"
        elif path == "/rules-diagram.jpg":
            file_path = Path(__file__).parent / "assets" / "Rock Paper Scissors Lizard Spock image.jpg"
            content_type = "image/jpeg"
        else:
            self._send_json(404, {"error": "Page not found."})
            return

        body = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, status_code, response):
        body = json.dumps(response).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        path = urlsplit(self.path).path.strip("/").lower()
        if path == "play":
            try:
                content_length = int(self.headers.get("Content-Length", "0"))
                payload = json.loads(self.rfile.read(content_length))
            except (ValueError, json.JSONDecodeError):
                self._send_json(400, {"error": "Request body must be valid JSON."})
                return

            if not isinstance(payload, dict) or not isinstance(payload.get("choice"), str):
                self._send_json(400, {"error": "JSON body must contain a string 'choice'."})
                return
            player_choice = payload["choice"].strip().lower()
        elif path in CHOICES:
            player_choice = path
        else:
            self._send_json(404, {"error": "Use POST /<choice> or POST /play."})
            return

        if player_choice not in CHOICES:
            self._send_json(400, {"error": f"Choice must be one of: {', '.join(CHOICES)}."})
            return

        computer_choice = random.choice(CHOICES)
        winner = determine_winner(player_choice, computer_choice)
        result = {"player": "win", "computer": "loss", "tie": "tie"}[winner]
        self._send_json(
            200,
            {
                "player": player_choice,
                "computer": computer_choice,
                "result": result,
            },
        )


def main():
    parser = argparse.ArgumentParser(description="Run the Rock, Paper, Scissors REST API.")
    parser.add_argument("--host", default="127.0.0.1", help="Interface to bind to.")
    parser.add_argument("--port", type=int, default=8000, help="Port to listen on.")
    args = parser.parse_args()

    server = HTTPServer((args.host, args.port), GameRequestHandler)
    print(f"Serving the game API at http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping the game API.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
