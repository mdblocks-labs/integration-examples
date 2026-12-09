---
mdblocks: 1
kind: switch
ports:
  in:
    action: Json
    ticket: Json
select: action
---

# route

Runs `reply` when `decide` trusts the draft and `escalate` when it does not.
`action` names the choice. Each choice ends in a message to the outside
world, so the switch has no outputs.

```mdb-wire
import reply
import escalate
```
