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
run takes `escalate`.

## Use your own

1. Put your keys in the `ANTHROPIC_API_KEY`, `NOTION_TOKEN`,
   `WHATSAPP_TOKEN` and `SLACK_BOT_TOKEN` secrets. Each block's page says
   where to get them.
2. Share your help pages with the Notion integration. Give each page a title
   that names its topic, such as "Refunds and returns": Notion's search
   matches titles only.
3. In `presets/samples.yaml`, set `phone_number_id` to your WhatsApp business
   number's ID and `channel` to your Slack channel's ID.
4. Save a message's webhook body as JSON, like
   [`samples/kettle.json`](samples/kettle.json), and point `event` at it.

Each run answers one message. WhatsApp sends new messages only to a webhook
and has no way to ask for them, so on this machine you start each run
yourself. When mdBlocks' hosted webhook trigger arrives, an automation with
`on.webhook` and `preset: meta` will run this workflow for every message
WhatsApp delivers, with `in.event: trigger.body`.

A reply goes out as soon as `decide` allows it; nobody approves it first.
