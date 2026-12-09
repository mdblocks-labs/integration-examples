"""fit.py — check each drafted post against its network's limits."""
import re

LINK = re.compile(r"https?://\S+")


def x_length(text):
    # X counts every link as 23 characters, whatever its length.
    return len(LINK.sub("x" * 23, text))


def run(draft):
    posts = {"x": draft["x"].strip(), "linkedin": draft["linkedin"].strip(),
             "reddit_title": draft["reddit_title"].strip(), "reddit_text": draft["reddit_text"].strip()}
    lengths = {"x": (x_length(posts["x"]), 280), "linkedin": (len(posts["linkedin"]), 3000),
               "reddit_title": (len(posts["reddit_title"]), 300), "reddit_text": (len(posts["reddit_text"]), 40000)}
    problems = [f"{name} is {length} characters, over {limit}" for name, (length, limit) in lengths.items() if length > limit]
    problems += [f"{name} is empty" for name, text in posts.items() if not text]
    if problems:
        raise ValueError("the draft does not fit: " + "; ".join(problems))
    return {"x": {"text": posts["x"]}, "linkedin": {"text": posts["linkedin"]},
            "reddit": {"title": posts["reddit_title"], "text": posts["reddit_text"]}}
