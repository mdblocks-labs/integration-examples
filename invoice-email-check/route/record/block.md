---
mdblocks: 1
kind: composite
ports:
  in:
    finding: Json
---

# record

Adds the invoice to the Notion database as one row.

```mdb-wire
import row
import create

@in.finding -> row.finding
row.page -> create.page
```
