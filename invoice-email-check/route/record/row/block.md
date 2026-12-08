---
mdblocks: 1
kind: leaf
execution: transform
ports:
  in:
    finding: Json
  out:
    page: Json
env:
  requires_python: ">=3.11"
code:
  lang: python
  entry: row.py
---

# row

The Notion row for a clean invoice: `Name` is the invoice number, then
`Vendor`, `PO`, `Amount` and `Currency`. Rename the keys here if your
database's columns are named differently.
