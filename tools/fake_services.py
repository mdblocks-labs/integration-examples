"""fake_services.py — a stand-in for Slack, Notion, WhatsApp, Anthropic and an echo endpoint.

The block tests and the offline preset point every block's `base_url` at this
server, so nothing reaches the real services. Run it with
`python3 tools/fake_services.py [port]` (default 8765).

Slack, Notion and WhatsApp answers are made from the request; Notion's search
finds the invented help pages in `HELP_PAGES`. Anthropic answers
are recordings in `tools/recordings/`, one file per request, named by the SHA-256
of the request's `model`, `messages` and `output_config` as canonical JSON. An
unknown request gets a 404 that names the file it looked for.
"""
import hashlib
import json
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

RECORDINGS = Path(__file__).parent / "recordings"
TOKENS = {
    "slack": "Bearer xoxb-test",
    "notion": "Bearer ntn_test",
    "whatsapp": "Bearer whatsapp-test",
    "anthropic": "sk-ant-test",
}

# An invented shop's help centre for Notion's search: title -> paragraphs.
HELP_PAGES = {
    "Refunds and returns": [
        "You can return any item within 30 days of delivery for a full refund.",
        "Items that arrive damaged are refunded or replaced at no cost. Send a photo of the damage with your order number.",
        "Refunds reach the original payment method within 5 business days of approval.",
    ],
    "Shipping times": [
        "Orders ship within 2 business days. Standard delivery takes 3 to 5 business days.",
    ],
    "Changing or cancelling an order": [
        "You can change or cancel an order until it ships. After that, return it instead.",
    ],
}


def help_page(title):
    page_id = hashlib.sha256(title.encode()).hexdigest()[:32]
    return {"object": "page", "id": page_id, "url": f"https://www.notion.so/{page_id}",
            "properties": {"title": {"id": "title", "type": "title", "title": [{"type": "text", "plain_text": title}]}}}


def request_key(body):
    picked = {name: body.get(name) for name in ("model", "messages", "output_config")}
    return hashlib.sha256(json.dumps(picked, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


class Handler(BaseHTTPRequestHandler):
    def version_string(self):
        return "fake-services"

    def date_time_string(self, timestamp=None):
        return "Mon, 08 Dec 2026 09:00:00 GMT"

    def log_message(self, format, *args):
        sys.stderr.write(f"fake_services: {format % args}\n")

    def send_json(self, status, value):
        data = json.dumps(value).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def read_body(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        return json.loads(raw) if raw else {}

    def notion_refusal(self):
        """Refuses a request without Notion's token or version header, and says whether it did."""
        if self.headers.get("Authorization") != TOKENS["notion"]:
            self.send_json(401, {"object": "error", "message": "API token is invalid."})
            return True
        if not self.headers.get("Notion-Version"):
            self.send_json(400, {"object": "error", "message": "Notion-Version header failed validation."})
            return True
        return False

    def do_GET(self):
        if self.path.startswith("/echo"):
            return self.echo(None)
        children = re.fullmatch(r"/v1/blocks/([0-9a-f]{32})/children(\?.*)?", self.path)
        if children:
            if self.notion_refusal():
                return
            title = next((t for t in HELP_PAGES if help_page(t)["id"] == children[1]), None)
            if title is None:
                return self.send_json(404, {"object": "error", "message": "Could not find block."})
            blocks = [{"object": "block", "type": "paragraph", "paragraph": {"rich_text": [{"type": "text", "plain_text": line}]}}
                      for line in HELP_PAGES[title]]
            return self.send_json(200, {"object": "list", "results": blocks, "has_more": False, "next_cursor": None})
        self.send_json(404, {"error": f"no route for GET {self.path}"})

    def do_POST(self):
        path = self.path.split("?")[0]
        body = self.read_body()
        if path == "/echo":
            return self.echo(body)
        if path == "/api/chat.postMessage":
            if self.headers.get("Authorization") != TOKENS["slack"]:
                return self.send_json(200, {"ok": False, "error": "invalid_auth"})
            if body.get("channel") == "C_MISSING":
                return self.send_json(200, {"ok": False, "error": "channel_not_found"})
            message = {"type": "message", "text": body.get("text", ""), "ts": "1765184400.000100"}
            return self.send_json(200, {"ok": True, "channel": body["channel"], "ts": message["ts"], "message": message})
        if path == "/v1/search":
            if self.notion_refusal():
                return
            query = body.get("query", "").lower()
            found = [help_page(t) for t in HELP_PAGES if query in t.lower()][: body.get("page_size", 100)]
            return self.send_json(200, {"object": "list", "results": found, "has_more": False, "next_cursor": None})
        if path == "/v1/pages":
            if self.headers.get("Authorization") != TOKENS["notion"]:
                return self.send_json(401, {"object": "error", "message": "API token is invalid."})
            if not self.headers.get("Notion-Version"):
                return self.send_json(400, {"object": "error", "message": "Notion-Version header failed validation."})
            page_id = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()[:32]
            return self.send_json(200, {"object": "page", "id": page_id, "url": f"https://www.notion.so/{page_id}", "parent": body["parent"]})
        if re.fullmatch(r"/v\d+\.\d+/[^/]+/messages", path) and not path.startswith("/v1/"):
            if self.headers.get("Authorization") != TOKENS["whatsapp"]:
                return self.send_json(401, {"error": {"message": "Invalid OAuth access token.", "code": 190}})
            if body.get("messaging_product") != "whatsapp":
                return self.send_json(400, {"error": {"message": "messaging_product is required", "code": 100}})
            return self.send_json(200, {"messaging_product": "whatsapp", "contacts": [{"input": body["to"], "wa_id": body["to"]}],
                                        "messages": [{"id": "wamid.TEST" + body["to"][-4:]}]})
        if path == "/v1/messages":
            # The SDK sends the key as x-api-key or, from API version 2026-10-21, as a bearer token.
            if TOKENS["anthropic"] not in (self.headers.get("x-api-key"), self.headers.get("Authorization", "").removeprefix("Bearer ")):
                return self.send_json(401, {"type": "error", "error": {"type": "authentication_error", "message": "invalid x-api-key"}})
            key = request_key(body)
            recording = RECORDINGS / f"{key}.json"
            if not recording.exists():
                sys.stderr.write(f"fake_services: no recording for this request; write {recording}\n{json.dumps(body)}\n")
                return self.send_json(404, {"type": "error", "error": {"type": "not_found_error", "message": f"no recording {key}.json"}})
            return self.send_json(200, json.loads(recording.read_text()))
        self.send_json(404, {"error": f"no route for POST {path}"})

    def echo(self, body):
        seen = {"method": self.command, "path": self.path, "authorization": self.headers.get("Authorization"),
                "content_type": self.headers.get("Content-Type"), "json": body}
        self.send_json(200, seen)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
