"""reddit_submit_post.py — submit one text or link post to a subreddit."""
import json
import os
import urllib.error
import urllib.parse
import urllib.request


def run(post, subreddit, user_agent, timeout_s):
    api = json.loads(os.environ["MDB_CONNECTION_REDDIT"])
    if not subreddit:
        raise ValueError("no subreddit: set the `subreddit` setting")
    if not user_agent:
        raise ValueError("no user_agent: Reddit asks for one like `script:my-posts:1.0 (by /u/yourname)`")
    if not post.get("title") or bool(post.get("text")) == bool(post.get("url")):
        raise ValueError("the post needs a `title` and either `text` or `url`")
    form = {"api_type": "json", "sr": subreddit.removeprefix("r/"), "title": post["title"]}
    form |= {"kind": "self", "text": post["text"]} if post.get("text") else {"kind": "link", "url": post["url"]}
    request = urllib.request.Request(
        f"{api['base_url'].rstrip('/')}/api/submit",
        data=urllib.parse.urlencode(form).encode(),
        headers={"Authorization": f"Bearer {os.environ[api['secret']]}", "User-Agent": user_agent,
                 "Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout_s) as response:
            answer = json.loads(response.read())["json"]
    except urllib.error.HTTPError as error:
        raise RuntimeError(f"Reddit refused the post ({error.code}): {error.reason}") from None
    # Reddit reports a refused post as HTTP 200 with errors like ["SUBREDDIT_NOEXIST", "that subreddit doesn't exist", "sr"].
    if answer.get("errors"):
        raise RuntimeError("Reddit refused the post: " + "; ".join(f"{code}: {text}" for code, text, *_ in answer["errors"]))
    return {"posted": {"id": answer["data"]["name"], "url": answer["data"]["url"]}}
