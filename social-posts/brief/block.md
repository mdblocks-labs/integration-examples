---
mdblocks: 1
kind: leaf
execution: transform
ports:
  in:
    notes: Bytes
  out:
    document: Json
env:
  requires_python: ">=3.11"
code:
  lang: python
  entry: brief.py
---

# brief

The week's notes as the text Claude drafts from. Empty notes fail the run,
so nothing is drafted from nothing.
