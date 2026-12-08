---
mdblocks: 1
kind: composite
ports:
  in:
    finding: Json
---

# alert

Writes the problems as a Slack message and posts it.

```mdb-wire
import message
import post

@in.finding -> message.finding
message.message -> post.message
```
