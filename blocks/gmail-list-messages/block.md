---
mdblocks: 1
kind: leaf
execution: io
ports:
  out:
    messages: Json
params:
  query:
    dtype: string
    default: ""
  max_results:
    dtype: int
    default: 20
  timeout_s:
    dtype: int
    default: 30
env:
  requires_python: ">=3.11"
code:
  lang: python
  entry: gmail_list_messages.py
connections:
  gmail:
    kind: http
    base_url: https://gmail.googleapis.com
    auth: bearer
    secret: GOOGLE_ACCESS_TOKEN
card:
  description: List the Gmail messages that match a search, or poll for new ones as an automation's source, with a Google sign-in, like n8n's Gmail Trigger.
  usage:
    - component
  title: Gmail list messages
  intended_use:
    - Starting a workflow for each new email that matches a search, such as invoices or orders.
  limitations:
    - Needs the `https://www.googleapis.com/auth/gmail.readonly` scope.
    - Returns message ids only. Read each one with Gmail get message.
    - A poll misses a message that starts to match the search late, for example one labelled later, unless it is among the newest 100 matches.
  task_tags:
    - search
  domain_tags:
    - gmail
    - google
    - email
  field: Data processing / Integration / Messaging
---

# Gmail list messages

Lists the messages that match `query`, newest first, with Gmail's
[`users.messages.list`](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/list)
and returns them in `messages` as `{"id", "threadId"}` objects. `query` is a
Gmail search, as typed in Gmail's search box, such as
`subject:invoice newer_than:7d`; empty lists every message. `max_results` is
from 1 to 500.

## Poll for new mail

Run as a command, the same file is an
[`on.poll`](https://mdblocks.com/docs/reference/automations) source: it
returns the messages that match `--query` and are new since the last poll,
oldest first, and the automation runs the workflow once for each:

```yaml
on:
  poll:
    command: [uv, run, --script, blocks/gmail-list-messages/gmail_list_messages.py, --query, subject:invoice]
    every: 5m
    secrets: [GOOGLE_ACCESS_TOKEN]
inputs:
  in.message: trigger.item
```

Each item's `data` is one `{"id", "threadId"}` object, ready for Gmail get
message. The cursor holds the ids of the newest 100 matching messages; a
poll reads Gmail's list from the newest until a page reaches one of them,
and returns what it has not seen. If none of them matches the search any
more, for example after they were all deleted, the poll fails and says to
start the automation again.

## Set up

1. Create a Google OAuth client and turn on the Gmail API, as
   [Connect Google and X accounts](https://mdblocks.com/docs/get-started/configuration/connect-google-and-x)
   says.
2. Sign in with the scope this block needs:

   ```sh
   mdb credentials add google --name google --client-id <id> --scope https://www.googleapis.com/auth/gmail.readonly
   ```

3. Set the `GOOGLE_ACCESS_TOKEN` secret to `credential://google`.

mdBlocks puts a fresh access token in `GOOGLE_ACCESS_TOKEN` before each run
and each poll; the block never sees a refresh token. A preset or a test
case can point the `gmail` connection at a stand-in server, and a poll's
`--base-url` does the same for the command.
