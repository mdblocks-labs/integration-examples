---
mdblocks: 1
kind: leaf
execution: io
ports:
  in:
    message: Json
  out:
    posted: Json
params:
  channel:
    dtype: string
    default: ""
  base_url:
    dtype: string
    default: "https://slack.com"
  timeout_s:
    dtype: int
    default: 30
env:
  requires_python: ">=3.11"
code:
  lang: python
  entry: slack_post_message.py
secrets:
  - SLACK_BOT_TOKEN
card:
  description: Post a message to a Slack channel with a bot token, like n8n's Slack node.
  usage:
    - component
  title: Slack post message
  intended_use:
    - Alerts and summaries from a workflow to a channel the Slack app has been added to.
  limitations:
    - Needs a bot token (`xoxb-…`) with the `chat:write` scope; it cannot post as a person.
    - Posts once per run. A failed post is not retried.
  task_tags:
    - notify
  domain_tags:
    - slack
    - messaging
  field: Data processing / Integration / Messaging
---

# Slack post message

Posts `message` to Slack with
[`chat.postMessage`](https://api.slack.com/methods/chat.postMessage) and
returns Slack's answer in `posted`: the channel, the message's timestamp
`ts` and the message as Slack stored it.

`message` is the method's JSON body. It needs `text`, `blocks` or both, and
may carry any other field the method takes, such as `thread_ts`. When it has
no `channel`, the `channel` setting is used: a channel ID such as
`C0123456789`, or a name the app can see.

## Set up

1. Create a Slack app, add the `chat:write` bot scope and install it to the
   workspace.
2. Copy its **Bot User OAuth Token** into the `SLACK_BOT_TOKEN` secret.
3. Invite the app to the channel (`/invite @your-app`).

Slack answers an error with HTTP 200 and `"ok": false`. The block raises with
Slack's error code, such as `channel_not_found` or `not_in_channel`, so the
run fails instead of reporting a message that was never posted.

`base_url` exists so the tests can point the block at a stand-in server;
leave it at `https://slack.com`.
