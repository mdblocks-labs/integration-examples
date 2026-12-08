---
mdblocks: 1
kind: composite
ports:
  in:
    email: Json
    schema: Json
    orders: Json
  out:
    finding: Json
card:
  description: Read an invoice email with Claude, check its totals against the line items and the purchase order, then post a Slack alert or add a Notion row.
  usage:
    - workflow
  title: Invoice email check
  domain_tags:
    - invoices
    - slack
    - notion
  field: Data processing / Integration / Messaging
---

# Invoice email check

**Does this invoice match what was ordered?** An invoice arrives by email.
Claude reads it into fields that [`schema.json`](schema.json) describes:
vendor, invoice number, purchase order, currency, total and line items.
`check` then does the arithmetic Claude is not trusted with: the line items
must add up to the total, and the purchase order must exist, be the vendor's
and have the same amount and currency.

An invoice with any problem goes to `alert`, which posts the problems to a
Slack channel. A clean one goes to `record`, which adds a row to a Notion
database. `route` is a `switch`: only one of the two runs, and the run shows
which.

```mdb-wire
import extract
import check
import route

@in.email -> extract.document
@in.schema -> extract.schema
extract.data -> check.invoice
@in.email -> check.email
@in.orders -> check.orders
check.action -> route.action
check.finding -> route.finding
check.finding -> @out.finding
```

## Try it without accounts

`presets/offline.yaml` points every service at a stand-in server on this
machine that answers like Slack, Notion and the Claude API. From the
repository root:

```sh
python3 tools/fake_services.py &
export SLACK_BOT_TOKEN=xoxb-test NOTION_TOKEN=ntn_test ANTHROPIC_API_KEY=sk-ant-test
mdb run invoice-email-check --preset invoice-email-check/presets/offline.yaml
```

The sample invoice INV-2041 lists 1,058.00 of goods and asks for 1,178.00,
so the run takes `alert`. Set `email` to `../samples/inv-3307.json` in the
preset and the run takes `record`.

## Use your own

1. Put your keys in the `ANTHROPIC_API_KEY`, `SLACK_BOT_TOKEN` and
   `NOTION_TOKEN` secrets. Each block's page says where to get them.
2. In `presets/samples.yaml`, set `channel` to your Slack channel's ID and
   `database_id` to a Notion database with the columns `Name` (title),
   `Vendor` (text), `PO` (text), `Amount` (number) and `Currency` (select).
3. Export the invoice email as JSON with `from`, `subject` and `body`, and
   your open purchase orders as a list like
   [`samples/orders.json`](samples/orders.json). Point the preset at them.

`automations/weekday-morning.yaml` runs the preset at 9:00 on weekdays. Start
it with `mdb automations start`.
