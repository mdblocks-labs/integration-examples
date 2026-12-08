---
mdblocks: 1
kind: switch
ports:
  in:
    action: Json
    finding: Json
select: action
---

# route

Runs `alert` when `check` found a problem and `record` when it found none.
`action` names the choice. Each choice ends in a message to the outside
world, so the switch has no outputs.

```mdb-wire
import alert
import record
```
