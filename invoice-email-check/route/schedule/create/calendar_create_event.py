"""calendar_create_event.py — create one event in a Google Calendar."""
import json
import os
import urllib.error
import urllib.parse
import urllib.request


def run(event, calendar_id, timeout_s):
    api = json.loads(os.environ["MDB_CONNECTION_CALENDAR"])
    request = urllib.request.Request(
        f"{api['base_url'].rstrip('/')}/calendar/v3/calendars/{urllib.parse.quote(calendar_id, safe='')}/events",
        data=json.dumps(event).encode(),
        headers={"Authorization": f"Bearer {os.environ[api['secret']]}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout_s) as response:
            answer = json.loads(response.read())
    except urllib.error.HTTPError as error:
        detail = json.loads(error.read() or b"{}").get("error", {}).get("message", error.reason)
        raise RuntimeError(f"Google Calendar refused the event ({error.code}): {detail}") from None
    return {"created": {"id": answer["id"], "url": answer["htmlLink"]}}
