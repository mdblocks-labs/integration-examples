---
mdblocks: 1
kind: leaf
execution: transform
ports:
  in:
    invoice: Json
    email: Json
    orders: Json
  out:
    finding: Json
    action: Json
env:
  requires_python: ">=3.11"
code:
  lang: python
  entry: check.py
---

# check

Checks the invoice Claude read against itself and against the open purchase
orders. A problem is any of:

- a field the schema requires that the email does not state;
- a due date that is not a `YYYY-MM-DD` date;
- line items whose amounts do not add up to the total;
- a purchase order that is not in `orders`, or is another vendor's;
- a total or currency that differs from the purchase order's.

Amounts are compared in cents. `finding` holds the invoice's fields, the
email's sender and subject, and the problems; `action` is `alert` when there
is at least one problem and `schedule` when there is none.
