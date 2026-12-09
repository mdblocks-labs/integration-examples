---
mdblocks: 1
kind: leaf
execution: transform
ports:
  in:
    message: Json
    draft: Json
    pages: Json
  out:
    ticket: Json
    action: Json
env:
  requires_python: ">=3.11"
code:
  lang: python
  entry: decide.py
---

# decide

Sends Claude's reply only when Claude rated it `high` and the search found
at least one help page, so a reply never rests on nothing but Claude's own
knowledge. Anything else goes to a person.

`ticket` holds the customer's message, the draft, Claude's reason and the
pages it drew on; `action` is `reply` or `escalate`.
