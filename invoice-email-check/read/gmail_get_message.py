"""gmail_get_message.py — read one Gmail message as from, subject, received and body."""
import base64
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime


def parts(part):
    yield part
    for child in part.get("parts", []):
        yield from parts(child)


def body_text(payload):
    """The first text/plain part, else the first text/html part, else empty."""
    texts = [p for p in parts(payload) if p["body"].get("data") and not p.get("filename")]
    for mime_type in ("text/plain", "text/html"):
        part = next((p for p in texts if p["mimeType"] == mime_type), None)
        if part:
            data = part["body"]["data"]
            return base64.urlsafe_b64decode(data + "=" * (-len(data) % 4)).decode("utf-8", errors="replace")
    return ""


def run(message, timeout_s):
    api = json.loads(os.environ["MDB_CONNECTION_GMAIL"])
    message_id = urllib.parse.quote(message["id"], safe="")
    request = urllib.request.Request(
        f"{api['base_url'].rstrip('/')}/gmail/v1/users/me/messages/{message_id}?format=full",
        headers={"Authorization": f"Bearer {os.environ[api['secret']]}"},
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout_s) as response:
            found = json.loads(response.read())
    except urllib.error.HTTPError as error:
        detail = json.loads(error.read() or b"{}").get("error", {}).get("message", error.reason)
        raise RuntimeError(f"Gmail refused the request ({error.code}): {detail}") from None
    headers = {h["name"].lower(): h["value"] for h in found["payload"].get("headers", [])}
    received = datetime.fromtimestamp(int(found["internalDate"]) / 1000, UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {"email": {"id": found["id"], "thread_id": found["threadId"], "from": headers.get("from"), "to": headers.get("to"),
                      "subject": headers.get("subject"), "received": received, "body": body_text(found["payload"])}}
