---
mdblocks: 1
kind: composite
ports:
  in:
    finding: Json
---

# schedule

Puts the invoice's payment on Google Calendar as an all-day event on its due
date.

```mdb-wire
import event
import create

@in.finding -> event.finding
event.event -> create.event
```
