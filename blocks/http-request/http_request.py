"""http_request.py — one HTTP request, described as JSON."""
import json
import os
import urllib.error
import urllib.parse
import urllib.request


def run(request, fail_on_status, timeout_s):
    url = request.get("url")
    if not url:
        raise ValueError("the request needs `url`")
    if request.get("query"):
        separator = "&" if urllib.parse.urlsplit(url).query else "?"
        url += separator + urllib.parse.urlencode(request["query"])
    headers = dict(request.get("headers", {}))
    data = None
    if "json" in request:
        data = json.dumps(request["json"]).encode()
        headers.setdefault("Content-Type", "application/json")
    elif "body" in request:
        data = request["body"].encode()
    api = json.loads(os.environ["MDB_CONNECTION_API"])
    token = os.environ.get(api["secret"], "")
    if token and not any(name.lower() == "authorization" for name in headers):
        headers["Authorization"] = f"Bearer {token}"
    outgoing = urllib.request.Request(url, data=data, headers=headers, method=request.get("method", "GET").upper())
    try:
        with urllib.request.urlopen(outgoing, timeout=timeout_s) as answer:
            status, answer_headers, raw = answer.status, dict(answer.headers), answer.read()
    except urllib.error.HTTPError as error:
        status, answer_headers, raw = error.code, dict(error.headers), error.read()
    text = raw.decode("utf-8", errors="replace")
    if fail_on_status and status >= 400:
        raise RuntimeError(f"{status} from {url}: {text[:300]}")
    body = text
    if answer_headers.get("Content-Type", "").split(";")[0].strip().endswith("json"):
        body = json.loads(text)
    return {"response": {"status": status, "headers": answer_headers, "body": body}}
