"""slack_post_message.py — post one message with Slack's chat.postMessage."""
import json
import os
import urllib.request


def run(message, channel, timeout_s):
    api = json.loads(os.environ["MDB_CONNECTION_SLACK"])
    body = dict(message)
    if not body.get("channel"):
        if not channel:
            raise ValueError("no channel: set the `channel` setting or put `channel` in the message")
        body["channel"] = channel
    if not body.get("text") and not body.get("blocks"):
        raise ValueError("the message needs `text` or `blocks`")
    request = urllib.request.Request(
        f"{api['base_url'].rstrip('/')}/api/chat.postMessage",
        data=json.dumps(body).encode(),
        headers={
            "Authorization": f"Bearer {os.environ[api['secret']]}",
            "Content-Type": "application/json; charset=utf-8",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout_s) as response:
        answer = json.loads(response.read())
    # Slack reports failures as HTTP 200 with ok: false.
    if not answer.get("ok"):
        raise RuntimeError(f"Slack refused the message: {answer.get('error', 'unknown error')}")
    return {"posted": {"channel": answer["channel"], "ts": answer["ts"], "message": answer.get("message", {})}}
