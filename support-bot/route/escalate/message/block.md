---
mdblocks: 1
kind: leaf
execution: transform
ports:
  in:
    ticket: Json
  out:
    message: Json
env:
  requires_python: ">=3.11"
code:
  lang: python
  entry: message.py
---

# message

The Slack message for a person to pick up: who wrote and what, Claude's
draft as a starting point, why it was not sent, and the help pages it used.
