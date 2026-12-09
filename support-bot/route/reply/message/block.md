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

The WhatsApp text message that carries the reply to the customer's number.
