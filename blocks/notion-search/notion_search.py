"""notion_search.py — find Notion pages by title and return their text."""
import json
import os
import urllib.error
import urllib.request

TEXT_BLOCKS = {"paragraph", "heading_1", "heading_2", "heading_3", "bulleted_list_item",
               "numbered_list_item", "to_do", "toggle", "quote", "callout"}


def call(url, body, token, notion_version, timeout_s):
    request = urllib.request.Request(
        url,
        data=None if body is None else json.dumps(body).encode(),
        headers={
            "Authorization": f"Bearer {token}",
            "Notion-Version": notion_version,
            "Content-Type": "application/json",
        },
        method="GET" if body is None else "POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout_s) as response:
            return json.loads(response.read())
    except urllib.error.HTTPError as error:
        detail = json.loads(error.read() or b"{}").get("message", error.reason)
        raise RuntimeError(f"Notion refused the request ({error.code}): {detail}") from None


def plain(rich_text):
    return "".join(part["plain_text"] for part in rich_text)


def run(search, max_pages, notion_version, timeout_s):
    api = json.loads(os.environ["MDB_CONNECTION_NOTION"])
    base, token = api["base_url"].rstrip("/"), os.environ[api["secret"]]
    body = {**search, "filter": {"property": "object", "value": "page"}, "page_size": max_pages}
    found = call(f"{base}/v1/search", body, token, notion_version, timeout_s)
    pages = []
    for page in found["results"][:max_pages]:
        title = next(plain(p["title"]) for p in page["properties"].values() if p["type"] == "title")
        children = call(f"{base}/v1/blocks/{page['id']}/children?page_size=100", None, token, notion_version, timeout_s)
        lines = [plain(b[b["type"]]["rich_text"]) for b in children["results"] if b["type"] in TEXT_BLOCKS]
        pages.append({"id": page["id"], "url": page["url"], "title": title, "text": "\n".join(lines)})
    return {"pages": pages}
