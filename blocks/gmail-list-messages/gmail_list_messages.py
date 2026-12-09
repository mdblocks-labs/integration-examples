# /// script
# requires-python = ">=3.11"
# ///
"""gmail_list_messages.py — list the messages that match a Gmail search, as a block or as an on.poll command."""
import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

PAGE = 100  # messages per list request when polling
SEEN = 100  # newest message ids the poll cursor keeps
MAX_ITEMS = 1000  # items one poll may return (automations spec §4.6)


def page(query, size, token, base_url, access_token, timeout_s):
    params = {"q": query, "maxResults": size} | ({"pageToken": token} if token else {})
    request = urllib.request.Request(
        f"{base_url.rstrip('/')}/gmail/v1/users/me/messages?{urllib.parse.urlencode(params)}",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout_s) as response:
            return json.loads(response.read())
    except urllib.error.HTTPError as error:
        detail = json.loads(error.read() or b"{}").get("error", {}).get("message", error.reason)
        raise RuntimeError(f"Gmail refused the request ({error.code}): {detail}") from None


def run(query, max_results, timeout_s):
    if not 1 <= max_results <= 500:
        raise ValueError("max_results must be from 1 to 500")
    api = json.loads(os.environ["MDB_CONNECTION_GMAIL"])
    answer = page(query, max_results, None, api["base_url"], os.environ[api["secret"]], timeout_s)
    return {"messages": answer.get("messages", [])}


def poll(request, query, base_url, access_token, timeout_s):
    """One poll: the matching messages not in the cursor's `seen`, oldest first."""
    if request["baseline"]:
        newest = page(query, PAGE, None, base_url, access_token, timeout_s).get("messages", [])
        return {"items": [{"id": m["id"], "data": m} for m in reversed(newest)], "cursor": {"seen": [m["id"] for m in newest]}}
    seen = set(request["cursor"]["seen"])
    listed, token = [], None
    while True:  # newest first, until a page reaches a message the last poll saw
        answer = page(query, PAGE, token, base_url, access_token, timeout_s)
        batch = answer.get("messages", [])
        listed += batch
        token = answer.get("nextPageToken")
        if not token or any(m["id"] in seen for m in batch):
            break
    if seen and not any(m["id"] in seen for m in listed):
        raise RuntimeError("no message the last poll saw matches the query any more, so new ones cannot be told apart; "
                           "disable and enable the automation to start from now")
    returned = [m for m in listed if m["id"] not in seen][-MAX_ITEMS:]
    kept = seen | {m["id"] for m in returned}
    return {"items": [{"id": m["id"], "data": m} for m in reversed(returned)],
            "cursor": {"seen": [m["id"] for m in listed if m["id"] in kept][:SEEN]}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="An mdBlocks on.poll command for new Gmail messages.")
    parser.add_argument("--query", required=True)
    parser.add_argument("--base-url", default="https://gmail.googleapis.com")
    parser.add_argument("--timeout-s", type=int, default=30)
    args = parser.parse_args()
    json.dump(poll(json.loads(sys.stdin.readline()), args.query, args.base_url, os.environ["GOOGLE_ACCESS_TOKEN"],
                   args.timeout_s), sys.stdout)
