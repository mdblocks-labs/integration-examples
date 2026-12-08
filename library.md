---
mdblocks: 1
name: Integration examples
description: Ready-made blocks that post to Slack, add Notion pages, send WhatsApp messages, extract JSON from text with Claude and call any HTTP API, like n8n's built-in nodes, plus an invoice email check that uses them.
tags:
  - integrations
  - slack
  - notion
  - whatsapp
  - claude
  - http
license: MIT
field: Data processing / Integration / Messaging
---

# Integration examples

Blocks that talk to outside services with a token from a secret, ready to
copy into a workflow, and one workflow that uses them.

| Block | What it does | Secret |
|---|---|---|
| [Slack post message](blocks/slack-post-message/) | Posts a message to a channel | `SLACK_BOT_TOKEN` |
| [Notion create page](blocks/notion-create-page/) | Adds a row to a database | `NOTION_TOKEN` |
| [WhatsApp send message](blocks/whatsapp-send-message/) | Sends a text or template message | `WHATSAPP_TOKEN` |
| [Claude extract to JSON](blocks/claude-extract-json/) | Reads text into JSON that matches a schema | `ANTHROPIC_API_KEY` |
| [HTTP request](blocks/http-request/) | Calls any HTTP API | `HTTP_REQUEST_TOKEN` |

[Invoice email check](invoice-email-check/) reads an invoice email with
Claude, checks the totals against the purchase order, and posts a Slack alert
or adds a Notion row.
