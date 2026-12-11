---
mdblocks: 1
kind: composite
ports:
  in:
    event: Json
    query_schema: Json
    draft_schema: Json
  out:
    ticket: Json
card:
  description: Answer a WhatsApp message from your Notion help pages with Claude, or hand it to a person in Slack when the pages do not cover it.
  usage:
    - workflow
  title: WhatsApp support bot
  domain_tags:
    - whatsapp
    - notion
    - slack
    - support
  field: Data processing / Integration / Messaging
---

# WhatsApp support bot

**Can the help pages answer this customer?** A customer writes to the
shop's WhatsApp number. `read` takes their message out of WhatsApp's webhook
body. Claude picks the words a help page's title would hold, and `search`
finds those pages in Notion with their text. Claude then drafts a reply from
the pages alone, rates it `high` or `low`, and says why.

`decide` sends the reply only when Claude rated it `high` and at least one
help page was found. Then `reply` sends it to the customer on WhatsApp.
Anything else goes to `escalate`, which posts the message, the draft and the
reason to a Slack channel for a person to answer. `route` is a `switch`:
only one of the two runs, and the run shows which.

```mdb-wire
import read
import query
import search
import brief
import draft
import decide
import route

@in.event -> read.event
read.text -> query.document
@in.query_schema -> query.schema
query.data -> search.search
read.message -> brief.message
search.pages -> brief.pages
brief.document -> draft.document
@in.draft_schema -> draft.schema
read.message -> decide.message
draft.data -> decide.draft
search.pages -> decide.pages
decide.action -> route.action
decide.ticket -> route.ticket
decide.ticket -> @out.ticket
```

## Try it without accounts

`presets/offline.yaml` points every service at a stand-in server on this
machine that answers like WhatsApp, Notion, Slack and the Claude API, with
three invented help pages. From the repository root:

```sh
python3 tools/fake_services.py &
export WHATSAPP_TOKEN=whatsapp-test NOTION_TOKEN=ntn_test SLACK_BOT_TOKEN=xoxb-test ANTHROPIC_API_KEY=sk-ant-test
mdb run support-bot --preset support-bot/presets/offline.yaml
```

In the sample, Ana's kettle arrived with a cracked lid. The refunds page
covers damage, so the run takes `reply`. Set `event` to
`../samples/gift-card.json` in the preset: no page covers gift cards, so the
run takes `escalate`. Add `--in event=support-bot/samples/read-receipt.json`
for a read receipt rather than a message: `read` declines, and the run ends
there as a success without sending anything.

## Use your own

1. Put your keys in the `ANTHROPIC_API_KEY`, `NOTION_TOKEN`,
   `WHATSAPP_TOKEN` and `SLACK_BOT_TOKEN` secrets. Each block's page says
   where to get them.
2. Share your help pages with the Notion integration. Give each page a title
   that names its topic, such as "Refunds and returns": Notion's search
   matches titles only.
3. In `presets/whatsapp.yaml`, set `phone_number_id` to your WhatsApp
   business number's ID and `channel` to your Slack channel's ID.
4. To answer one message by hand, save its webhook body as JSON, like
   [`samples/kettle.json`](samples/kettle.json), and run
   `mdb run support-bot --preset support-bot/presets/whatsapp.yaml --in event=<file>`.

## Answer every message

[`automations/new-message.yaml`](automations/new-message.yaml) runs the
workflow for each delivery WhatsApp posts to its webhook, with the body as
`event`. mdBlocks cloud hosts the webhook URL, so the automation runs in your
cloud workspace: a plain `mdb automations enable` on this machine refuses it
with `L559`.

1. Link the project to a workspace with `mdb cloud link`.
2. Set each secret at the workspace with `mdb cloud secrets set <NAME>`,
   which reads the value from standard input: the four keys above, and
   `WHATSAPP_APP_SECRET`, the App secret under App settings > Basic in Meta's
   app dashboard. mdBlocks checks each delivery's signature with it.
3. Run `mdb automations enable support-bot:new-message --cloud`. It prints
   the webhook URL once, so copy it then. `mdb automations rotate-url`
   makes a new one if you lose it.
4. In Meta's app dashboard, open WhatsApp > Configuration and edit the
   webhook. Paste the URL as the Callback URL and enter any text as the
   Verify token: mdBlocks answers Meta's check without reading
   `hub.verify_token`, so the URL is what keeps the webhook private. Then
   subscribe to the `messages` field.
5. Try it with Run now, which takes the body from a file:
   `mdb automations run support-bot:new-message --file support-bot/samples/kettle.json`.

WhatsApp posts delivery and read receipts to the same URL as messages. For
those, `read` declines: the run ends as a success and sends nothing.

A reply goes out as soon as `decide` allows it; nobody approves it first.
