---
mdblocks: 1
kind: leaf
execution: transform
ports:
  in:
    finding: Json
  out:
    row: Json
env:
  requires_python: ">=3.11"
code:
  lang: python
  entry: row.py
---

# row

The Sheets row for an invoice with problems: invoice number, vendor,
purchase order, total, currency, due date, the problems joined by `; `, and
the email's sender and subject. A value Claude did not find is an empty
cell. Reorder the list here if your sheet's columns differ.
