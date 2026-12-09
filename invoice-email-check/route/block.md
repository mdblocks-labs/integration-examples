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

Runs `alert` when `check` found a problem and `schedule` when it found none.
`action` names the choice. Each choice ends in a change in the outside
world, so the switch has no outputs.

```mdb-wire
import alert
import schedule
```
