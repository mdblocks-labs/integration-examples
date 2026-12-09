"""x_create_post.py — publish one post on X with POST /2/tweets."""
import json
import os
import urllib.error
import urllib.request


def run(post, timeout_s):
    api = json.loads(os.environ["MDB_CONNECTION_X"])
    if not post.get("text") and not post.get("media"):
        raise ValueError("the post needs `text` or `media`")
    request = urllib.request.Request(
        f"{api['base_url'].rstrip('/')}/2/tweets",
        data=json.dumps(post).encode(),
        headers={"Authorization": f"Bearer {os.environ[api['secret']]}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout_s) as response:
            answer = json.loads(response.read())
    except urllib.error.HTTPError as error:
        problem = json.loads(error.read() or b"{}")
        detail = problem.get("detail") or problem.get("title") or error.reason
        raise RuntimeError(f"X refused the post ({error.code}): {detail}") from None
    post_id = answer["data"]["id"]
    return {"posted": {"id": post_id, "text": answer["data"]["text"], "url": f"https://x.com/i/web/status/{post_id}"}}
