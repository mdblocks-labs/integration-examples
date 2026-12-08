---
mdblocks: 1
kind: leaf
execution: transform
ports:
  in:
    finding: Json
  out:
    message: Json
env:
  requires_python: ">=3.11"
code:
  lang: python
  entry: message.py
---

# message

The Slack message for an invoice with problems: one line naming it, one
bullet per problem, and the email it came from.
