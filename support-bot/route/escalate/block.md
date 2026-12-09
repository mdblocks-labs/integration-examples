---
mdblocks: 1
kind: composite
ports:
  in:
    ticket: Json
---

# escalate

Posts the customer's message, Claude's draft and its reason to a Slack
channel, for a person to answer.

```mdb-wire
import message
import post

@in.ticket -> message.ticket
message.message -> post.message
```
