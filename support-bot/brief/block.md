---
mdblocks: 1
kind: leaf
execution: transform
ports:
  in:
    message: Json
    pages: Json
  out:
    document: Json
env:
  requires_python: ">=3.11"
code:
  lang: python
  entry: brief.py
---

# brief

What Claude reads to draft the reply: the customer's first name and message,
and the title, link and text of each help page the search found. The
customer's number stays out of it.
