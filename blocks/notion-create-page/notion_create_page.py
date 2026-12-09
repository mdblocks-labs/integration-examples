"""notion_create_page.py — create one Notion page, by default a row of a database."""
import json
import os
import urllib.error
import urllib.request


def run(page, database_id, notion_version, timeout_s):
    api = json.loads(os.environ["MDB_CONNECTION_NOTION"])
    body = dict(page)
    if "parent" not in body:
        if not database_id:
            raise ValueError("no parent: set `database_id` or put `parent` in the page")
        body["parent"] = {"database_id": database_id}
    request = urllib.request.Request(
        f"{api['base_url'].rstrip('/')}/v1/pages",
        data=json.dumps(body).encode(),
        headers={
            "Authorization": f"Bearer {os.environ[api['secret']]}",
            "Notion-Version": notion_version,
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout_s) as response:
            answer = json.loads(response.read())
    except urllib.error.HTTPError as error:
        detail = json.loads(error.read() or b"{}").get("message", error.reason)
        raise RuntimeError(f"Notion refused the page ({error.code}): {detail}") from None
    return {"created": {"id": answer["id"], "url": answer.get("url", "")}}
