---
mdblocks: 1
kind: composite
ports:
  in:
    ticket: Json
---

# reply

Sends Claude's draft to the customer on WhatsApp.

```mdb-wire
import message
import send

@in.ticket -> message.ticket
message.message -> send.message
```
