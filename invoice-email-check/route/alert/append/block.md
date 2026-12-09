---
mdblocks: 1
kind: leaf
execution: io
ports:
  in:
    row: Json
  out:
    appended: Json
params:
  spreadsheet_id:
    dtype: string
    default: ""
  range:
    dtype: string
    default: "Sheet1"
  timeout_s:
    dtype: int
    default: 30
env:
  requires_python: ">=3.11"
code:
  lang: python
  entry: sheets_append_row.py
connections:
  sheets:
    kind: http
    base_url: https://sheets.googleapis.com
    auth: bearer
    secret: GOOGLE_ACCESS_TOKEN
card:
  description: Add a row to the bottom of a Google Sheets tab, with a Google sign-in, like n8n's Google Sheets node.
  usage:
    - component
  title: Google Sheets append row
  intended_use:
    - Keeping a log of what a workflow found, one row per record, in a sheet people already use.
  limitations:
    - Needs the `https://www.googleapis.com/auth/spreadsheets` scope, which reaches every sheet the account can edit.
    - Values are stored as given, so a date or a formula is stored as text.
  task_tags:
    - record
  domain_tags:
    - google-sheets
    - google
  field: Data processing / Integration / Databases
---

# Google Sheets append row

Adds `row`, a list of cell values such as `["INV-2041", "Alder Supply Co.", 1178.0]`,
below the last row of the table in `range` with Sheets'
[`spreadsheets.values.append`](https://developers.google.com/workspace/sheets/api/reference/rest/v4/spreadsheets.values/append),
and returns Google's `updates` in `appended`: the `updatedRange` it wrote
and the counts.

`range` is a tab's name, such as `Invoices`, or a range on it, such as
`Invoices!A:G`. Values are sent as `RAW`, so text that starts with `=` from
an email stays text and never runs as a formula.

## Set up

1. Turn on the Google Sheets API for your OAuth client, and sign in with the
   `https://www.googleapis.com/auth/spreadsheets` scope, as
   [Connect Google and X accounts](https://mdblocks.com/docs/get-started/configuration/connect-google-and-x)
   says. Set the `GOOGLE_ACCESS_TOKEN` secret to the credential.
2. Copy the sheet's ID, the part of its link between `/d/` and `/edit`, into
   `spreadsheet_id`.

A Sheets error, such as a tab that does not exist, fails the run with
Google's message. A preset or a test case can point the `sheets`
connection at a stand-in server.
