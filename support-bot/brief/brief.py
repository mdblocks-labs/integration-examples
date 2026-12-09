"""brief.py — the customer's message and the help pages, for Claude to answer from."""


def run(message, pages):
    return {"document": {
        "customer": message["name"].split(" ")[0],
        "message": message["text"],
        "help_pages": [{"title": p["title"], "url": p["url"], "text": p["text"]} for p in pages],
    }}
