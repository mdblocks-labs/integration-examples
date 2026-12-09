---
mdblocks: 1
name: Integration examples
description: mdBlocks blocks for Slack, Notion, WhatsApp, Claude and any HTTP API, like n8n's nodes, plus an invoice check and a WhatsApp support bot that use them.
tags:
  - integrations
  - slack
  - notion
  - whatsapp
  - gmail
  - google-sheets
  - google-calendar
  - x
  - linkedin
  - reddit
  - claude
  - http
license: MIT
field: Data processing / Integration / Messaging
---

# Integration examples

Blocks that talk to outside services with a token from a secret or an
OAuth sign-in, ready to copy into a workflow, and three workflows that use
them.

| Block | What it does | Secret |
|---|---|---|
| [Slack post message](blocks/slack-post-message/) | Posts a message to a channel | `SLACK_BOT_TOKEN` |
| [Notion create page](blocks/notion-create-page/) | Adds a row to a database | `NOTION_TOKEN` |
| [Notion search](blocks/notion-search/) | Finds pages by title, with their text | `NOTION_TOKEN` |
| [WhatsApp send message](blocks/whatsapp-send-message/) | Sends a text or template message | `WHATSAPP_TOKEN` |
| [WhatsApp read message](blocks/whatsapp-read-message/) | Reads the message in a webhook delivery | none |
| [Gmail list messages](blocks/gmail-list-messages/) | Lists messages that match a search, or polls for new ones | `GOOGLE_ACCESS_TOKEN` |
| [Gmail get message](blocks/gmail-get-message/) | Reads one message's sender, subject and text | `GOOGLE_ACCESS_TOKEN` |
| [Google Sheets append row](blocks/sheets-append-row/) | Adds a row to a tab | `GOOGLE_ACCESS_TOKEN` |
| [Google Calendar create event](blocks/calendar-create-event/) | Creates an event | `GOOGLE_ACCESS_TOKEN` |
| [X create post](blocks/x-create-post/) | Publishes a post | `X_ACCESS_TOKEN` |
| [LinkedIn create post](blocks/linkedin-create-post/) | Publishes a text post | `LINKEDIN_ACCESS_TOKEN` |
| [Reddit submit post](blocks/reddit-submit-post/) | Submits a post to a subreddit | `REDDIT_ACCESS_TOKEN` |
| [Claude extract to JSON](blocks/claude-extract-json/) | Reads text into JSON that matches a schema | `ANTHROPIC_API_KEY` |
| [HTTP request](blocks/http-request/) | Calls any HTTP API | `HTTP_REQUEST_TOKEN` |

[Invoice email check](invoice-email-check/) reads each new invoice email in
Gmail with Claude and checks the totals against the purchase order. It logs
an invoice with a problem to Google Sheets and Slack, and puts a clean one's
due date on Google Calendar.

[WhatsApp support bot](support-bot/) answers a WhatsApp message from Notion
help pages with Claude, or posts it to Slack for a person when the pages do
not cover it.

[Weekly social posts](social-posts/) drafts a post for X, LinkedIn and
Reddit from the week's notes with Claude every Monday, and waits for a person
to approve them before any is published.
