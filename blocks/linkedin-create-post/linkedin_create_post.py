"""linkedin_create_post.py — publish one post on LinkedIn as the signed-in member."""
import json
import os
import re
import urllib.error
import urllib.request


def call(url, body, version, timeout_s):
    headers = {"Authorization": f"Bearer {os.environ['LINKEDIN_ACCESS_TOKEN']}"}
    if body is not None:
        headers |= {"Content-Type": "application/json", "LinkedIn-Version": version, "X-Restli-Protocol-Version": "2.0.0"}
    request = urllib.request.Request(url, data=None if body is None else json.dumps(body).encode(), headers=headers,
                                     method="GET" if body is None else "POST")
    try:
        with urllib.request.urlopen(request, timeout=timeout_s) as response:
            return response.headers, json.loads(response.read() or b"{}")
    except urllib.error.HTTPError as error:
        detail = json.loads(error.read() or b"{}").get("message", error.reason)
        raise RuntimeError(f"LinkedIn refused the post ({error.code}): {detail}") from None


def run(post, visibility, linkedin_version, base_url, timeout_s):
    if not post.get("text"):
        raise ValueError("the post needs `text`")
    base = base_url.rstrip("/")
    _, me = call(f"{base}/v2/userinfo", None, linkedin_version, timeout_s)
    # Posts take "little text": these characters are markup unless escaped.
    commentary = re.sub(r"([\\|{}@\[\]()<>#*_~])", r"\\\1", post["text"])
    headers, _ = call(f"{base}/rest/posts", {
        "author": f"urn:li:person:{me['sub']}",
        "commentary": commentary,
        "visibility": visibility,
        "distribution": {"feedDistribution": "MAIN_FEED", "targetEntities": [], "thirdPartyDistributionChannels": []},
        "lifecycleState": "PUBLISHED",
        "isReshareDisabledByAuthor": False,
    }, linkedin_version, timeout_s)
    urn = headers["x-restli-id"]
    return {"posted": {"id": urn, "url": f"https://www.linkedin.com/feed/update/{urn}/"}}
