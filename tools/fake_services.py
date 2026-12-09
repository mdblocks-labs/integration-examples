"""fake_services.py — a stand-in for Slack, Notion, WhatsApp, Gmail, Sheets, Calendar, X, LinkedIn, Reddit, Anthropic and an echo endpoint.

The block tests and the offline preset point every connection's `base_url` at
this server, so nothing reaches the real services. Run it with
`python3 tools/fake_services.py [port]` (default 8765).

Slack, Notion, WhatsApp, Sheets, Calendar, X, LinkedIn and Reddit answers are
made from the request, so a post's id changes when its text does;
Notion's search finds the invented help pages in `HELP_PAGES`, and Gmail serves
the invented messages in `MAILBOX`. Anthropic answers
are recordings in `tools/recordings/`, one file per request, named by the SHA-256
of the request's `model`, `messages` and `output_config` as canonical JSON. An
unknown request gets a 404 that names the file it looked for.
"""
import base64
import hashlib
import json
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

RECORDINGS = Path(__file__).parent / "recordings"
TOKENS = {
    "slack": "Bearer xoxb-test",
    "notion": "Bearer ntn_test",
    "whatsapp": "Bearer whatsapp-test",
    "google": "Bearer google-test",
    "x": "Bearer x-test",
    "linkedin": "Bearer linkedin-test",
    "reddit": "Bearer reddit-test",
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


# An invented Gmail inbox, newest first: id -> (internalDate in ms, from, subject, body).
MAILBOX = {
    "19af3c2e5d7b1307": (1796661600000, "Juniper Print & Pack <accounts@juniper-print.example>",
                         "Juniper Print & Pack: invoice INV-3307",
                         "Hi,\n\nInvoice INV-3307 for your order PO-7745 is repeated below.\n\n"
                         "  2,000 x Shipping labels, 4x6     @ 0.12   =   240.00\n"
                         "    400 x Mailer boxes, small      @ 0.85   =   340.00\n"
                         "      1 x Plate setup                       =    62.40\n\n"
                         "Total: 642.40 USD, due by 21 December 2026.\n\nBest regards,\nJuniper Print & Pack"),
    "19af2b9c41e02041": (1796656320000, "Alder Supply Co. <billing@alder-supply.example>",
                         "Invoice INV-2041 for PO-7731",
                         "Hello,\n\nPlease find our invoice INV-2041 for purchase order PO-7731.\n\n"
                         "  40 x Pallet wrap, 500 m      @ 18.50   =   740.00\n"
                         "  12 x Corner boards, 1.2 m    @  9.25   =   111.00\n"
                         "   3 x Strapping kit           @ 69.00   =   207.00\n\n"
                         "Total due: USD 1,178.00 by 6 January 2027.\n\nThank you,\nAlder Supply Co."),
    "19af1a07c3d96e10": (1796648400000, "Priya Nair <priya@example.com>", "Lunch on Friday?",
                         "Are you free for lunch on Friday? The usual place at 12:30."),
}


def gmail_matches(query, subject):
    """The fake understands only `subject:<word>` terms, which must all be in the subject."""
    words = [term.removeprefix("subject:").lower() for term in query.split() if term.startswith("subject:")]
    return all(word in subject.lower() for word in words)


def gmail_message(message_id):
    internal_date, sender, subject, body = MAILBOX[message_id]
    data = base64.urlsafe_b64encode(body.encode()).decode().rstrip("=")
    headers = [{"name": "From", "value": sender}, {"name": "To", "value": "ap@example.com"}, {"name": "Subject", "value": subject}]
    return {"id": message_id, "threadId": message_id, "labelIds": ["INBOX"], "snippet": body[:100],
            "internalDate": str(internal_date), "sizeEstimate": len(body),
            "payload": {"partId": "", "mimeType": "multipart/alternative", "filename": "", "headers": headers, "body": {"size": 0},
                        "parts": [{"partId": "0", "mimeType": "text/plain", "filename": "",
                                   "headers": [{"name": "Content-Type", "value": "text/plain; charset=UTF-8"}],
                                   "body": {"size": len(body), "data": data}}]}}


def google_error(code, message, status):
    return {"error": {"code": code, "message": message, "status": status}}


def help_page(title):
    page_id = hashlib.sha256(title.encode()).hexdigest()[:32]
    return {"object": "page", "id": page_id, "url": f"https://www.notion.so/{page_id}",
            "properties": {"title": {"id": "title", "type": "title", "title": [{"type": "text", "plain_text": title}]}}}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def base36(number):
    digits = ""
    while number:
        number, rest = divmod(number, 36)
        digits = "0123456789abcdefghijklmnopqrstuvwxyz"[rest] + digits
    return digits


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

    def send_json(self, status, value, headers=()):
        data = json.dumps(value).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        for name, header in headers:
            self.send_header(name, header)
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

    def google_refusal(self):
        """Refuses a request without the Google test token, and says whether it did."""
        if self.headers.get("Authorization") != TOKENS["google"]:
            self.send_json(401, google_error(401, "Request had invalid authentication credentials.", "UNAUTHENTICATED"))
            return True
        return False

    def do_GET(self):
        if self.path.startswith("/echo"):
            return self.echo(None)
        url = urlsplit(self.path)
        if url.path.startswith("/gmail/v1/users/me/messages"):
            if self.google_refusal():
                return
            query = {name: values[0] for name, values in parse_qs(url.query).items()}
            if url.path == "/gmail/v1/users/me/messages":
                found = [i for i, (_, _, subject, _) in MAILBOX.items() if gmail_matches(query.get("q", ""), subject)]
                start = int(query.get("pageToken", 0))
                end = start + int(query.get("maxResults", 100))
                answer = {"messages": [{"id": i, "threadId": i} for i in found[start:end]], "resultSizeEstimate": len(found)}
                if end < len(found):
                    answer["nextPageToken"] = str(end)
                return self.send_json(200, answer)
            message_id = url.path.removeprefix("/gmail/v1/users/me/messages/")
            if message_id not in MAILBOX:
                return self.send_json(404, google_error(404, "Requested entity was not found.", "NOT_FOUND"))
            return self.send_json(200, gmail_message(message_id))
        if url.path == "/v2/userinfo":
            if self.headers.get("Authorization") != TOKENS["linkedin"]:
                return self.send_json(401, {"status": 401, "message": "Invalid access token"})
            return self.send_json(200, {"sub": "782bbtaQ", "name": "Ada Example", "given_name": "Ada", "family_name": "Example"})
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
        if path == "/api/submit":
            return self.reddit_submit()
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
        sheets = re.fullmatch(r"/v4/spreadsheets/([^/]+)/values/([^/]+):append", path)
        if sheets:
            if self.google_refusal():
                return
            if sheets[1] == "missing":
                return self.send_json(404, google_error(404, "Requested entity was not found.", "NOT_FOUND"))
            sheet = unquote(sheets[2]).split("!")[0]
            width = len(body["values"][0])
            return self.send_json(200, {"spreadsheetId": sheets[1], "tableRange": f"{sheet}!A1:{chr(64 + width)}1",
                                        "updates": {"spreadsheetId": sheets[1], "updatedRange": f"{sheet}!A2:{chr(64 + width)}2",
                                                    "updatedRows": 1, "updatedColumns": width, "updatedCells": width}})
        calendar = re.fullmatch(r"/calendar/v3/calendars/([^/]+)/events", path)
        if calendar:
            if self.google_refusal():
                return
            if "start" not in body or "end" not in body:
                return self.send_json(400, google_error(400, "Missing end time.", "INVALID_ARGUMENT"))
            event_id = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()[:26]
            return self.send_json(200, {"kind": "calendar#event", "id": event_id, "status": "confirmed",
                                        "htmlLink": f"https://www.google.com/calendar/event?eid={event_id}",
                                        "summary": body.get("summary"), "start": body["start"], "end": body["end"]})
        if path == "/2/tweets":
            if self.headers.get("Authorization") != TOKENS["x"]:
                return self.send_json(401, {"title": "Unauthorized", "type": "about:blank", "status": 401, "detail": "Unauthorized"})
            if len(body.get("text", "")) > 280:
                return self.send_json(400, {"title": "Invalid Request", "status": 400, "detail": "Your post text is too long."})
            post_id = str(1990000000000000000 + int(digest(body), 16) % 10**16)
            return self.send_json(201, {"data": {"id": post_id, "text": body["text"], "edit_history_tweet_ids": [post_id]}})
        if path == "/rest/posts":
            if self.headers.get("Authorization") != TOKENS["linkedin"]:
                return self.send_json(401, {"status": 401, "message": "Invalid access token"})
            if not re.fullmatch(r"\d{6}", self.headers.get("LinkedIn-Version", "")):
                return self.send_json(400, {"status": 400, "code": "VERSION_MISSING", "message": "A version must be present."})
            if self.headers.get("X-Restli-Protocol-Version") != "2.0.0" or body.get("author") != "urn:li:person:782bbtaQ":
                return self.send_json(422, {"status": 422, "message": "ERROR :: /author :: is not the member who signed in"})
            urn = f"urn:li:share:{7400000000000000000 + int(digest(body), 16) % 10**16}"
            return self.send_json(201, {}, [("x-restli-id", urn)])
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

    def reddit_submit(self):
        if self.headers.get("Authorization") != TOKENS["reddit"]:
            return self.send_json(401, {"message": "Unauthorized", "error": 401})
        # Reddit throttles requests with a generic User-Agent.
        if self.headers.get("User-Agent", "Python-urllib").startswith("Python-urllib"):
            return self.send_json(429, {"message": "Too Many Requests", "error": 429})
        raw = self.rfile.read(int(self.headers.get("Content-Length", 0))).decode()
        form = {name: values[0] for name, values in parse_qs(raw).items()}
        if form.get("sr") == "no-such-subreddit":
            return self.send_json(200, {"json": {"errors": [["SUBREDDIT_NOEXIST", "that subreddit doesn't exist", "sr"]]}})
        post_id = base36(int(digest(form), 16) % 36**7)
        slug = re.sub(r"[^a-z0-9_]+", "", form["title"].lower().replace(" ", "_"))[:50]
        url = f"https://www.reddit.com/r/{form['sr']}/comments/{post_id}/{slug}/"
        return self.send_json(200, {"json": {"errors": [], "data": {"url": url, "drafts_count": 0, "id": post_id, "name": f"t3_{post_id}"}}})

    def echo(self, body):
        seen = {"method": self.command, "path": self.path, "authorization": self.headers.get("Authorization"),
                "content_type": self.headers.get("Content-Type"), "json": body}
        self.send_json(200, seen)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
