---
mdblocks: 1
kind: composite
ports:
  in:
    message: Json
    schema: Json
    orders: Json
  out:
    finding: Json
card:
  description: Read each new invoice email in Gmail with Claude and check it against the purchase order, then log a problem to Google Sheets and Slack, or put the payment's due date on Google Calendar.
  usage:
    - workflow
  title: Invoice email check
  domain_tags:
    - invoices
    - gmail
    - google-sheets
    - google-calendar
    - slack
  field: Data processing / Integration / Messaging
---

# Invoice email check

**Does this invoice match what was ordered, and when is it due?** An
automation polls Gmail every 5 minutes for new mail whose subject says
"invoice", and runs this workflow once for each message. `read` fetches the
message from Gmail. Claude reads it into fields that
[`schema.json`](schema.json) describes: vendor, invoice number, purchase
order, currency, total, due date and line items. `check` then does the
arithmetic Claude is not trusted with: the line items must add up to the
total, and the purchase order must exist, be the vendor's and have the same
amount and currency.

## Where an invoice goes

`route` is a `switch`: one of its two choices runs, and the run shows which.

- **`alert`**, when `check` finds any problem: a field missing (the due date
  included), a due date that is not a date, line items that do not add up,
  or a purchase order that is unknown, another vendor's, or for a different
  amount or currency. The invoice and its problems go to a Google Sheet as
  one row, and the problems go to a Slack channel for a person to look at.
- **`schedule`**, when it finds none: an all-day event on the due date goes
  on Google Calendar, so the payment is not missed.

```mdb-wire
import read
import extract
import check
import route

@in.message -> read.message
read.email -> extract.document
@in.schema -> extract.schema
extract.data -> check.invoice
read.email -> check.email
@in.orders -> check.orders
check.action -> route.action
check.finding -> route.finding
check.finding -> @out.finding
```

## Try it without accounts

`presets/offline.yaml` points every service at a stand-in server on this
machine that answers like Gmail, Sheets, Slack, Calendar and the Claude API.
Its inbox holds two invented invoices and one other email. From the
repository root:

```sh
python3 tools/fake_services.py &
export GOOGLE_ACCESS_TOKEN=google-test SLACK_BOT_TOKEN=xoxb-test ANTHROPIC_API_KEY=sk-ant-test
mdb run invoice-email-check --preset invoice-email-check/presets/offline.yaml
```

The sample invoice INV-2041 lists 1,058.00 of goods and asks for 1,178.00,
so the run takes `alert`. Add
`--in message=invoice-email-check/samples/inv-3307.json` and the run takes
`schedule`, with an event on 21 December 2026.

## Use your own

1. Create a Google OAuth client with the Gmail, Sheets and Calendar APIs
   turned on, as
   [Connect Google and X accounts](https://mdblocks.com/docs/get-started/configuration/connect-google-and-x)
   says, and sign in with the three scopes the blocks need:

   ```sh
   mdb credentials add google --name google --client-id <id> \
     --scope https://www.googleapis.com/auth/gmail.readonly \
     --scope https://www.googleapis.com/auth/spreadsheets \
     --scope https://www.googleapis.com/auth/calendar.events.owned
   ```

2. Set the `GOOGLE_ACCESS_TOKEN` secret to `credential://google`, and put
   your keys in the `ANTHROPIC_API_KEY` and `SLACK_BOT_TOKEN` secrets. Each
   block's page says where to get them.
3. In `presets/inbox.yaml`, set `spreadsheet_id` to a Google Sheet with a tab
   named `Invoices` and `channel` to your Slack channel's ID. Point `orders`
   at your open purchase orders, a list like
   [`samples/orders.json`](samples/orders.json).
4. Change `--query` in
   [`automations/new-invoice.yaml`](automations/new-invoice.yaml) if your
   invoices are found by another Gmail search, such as `from:billing@`.
   Turn it on with `mdb automations enable invoice-email-check:new-invoice`
   and keep `mdb automations start` running.

The automation's first poll only notes the invoices already in the inbox,
so it starts with the next one that arrives. The Sheets row, the Slack post
and the Calendar event go out as soon as `check` decides; nobody approves
them first. Running the workflow twice for one email adds a second row,
post or event.
