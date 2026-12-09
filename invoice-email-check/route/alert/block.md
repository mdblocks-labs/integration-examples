---
mdblocks: 1
kind: composite
ports:
  in:
    finding: Json
---

# alert

Adds the invoice and its problems to a Google Sheet as one row, and posts
the problems to a Slack channel.

```mdb-wire
import row
import append
import message
import post

@in.finding -> row.finding
row.row -> append.row
@in.finding -> message.finding
message.message -> post.message
```
