---
mdblocks: 1
kind: leaf
execution: transform
ports:
  in:
    finding: Json
  out:
    event: Json
env:
  requires_python: ">=3.11"
code:
  lang: python
  entry: event.py
---

# event

The Calendar event for a clean invoice: an all-day event on its due date,
titled with the invoice, the amount and the vendor, and marked free so it
does not block the day. Its description names the purchase order and the
email.
