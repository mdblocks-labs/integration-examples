---
mdblocks: 1
kind: leaf
execution: transform
ports:
  in:
    draft: Json
  out:
    x: Json
    linkedin: Json
    reddit: Json
env:
  requires_python: ">=3.11"
code:
  lang: python
  entry: fit.py
---

# fit

Checks each drafted post against its network's limits, which Claude is not
trusted to count, and splits the draft into the three posts. X allows 280
characters and counts each link as 23. LinkedIn allows 3,000. A Reddit title
allows 300 and a text post 40,000. A post over its limit fails the run and
says which, so nothing waits for approval that a network would refuse.
