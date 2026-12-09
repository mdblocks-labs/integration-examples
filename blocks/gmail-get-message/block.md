---
mdblocks: 1
kind: leaf
execution: io
ports:
  in:
    message: Json
  out:
    email: Json
params:
  timeout_s:
    dtype: int
    default: 30
env:
  requires_python: ">=3.11"
code:
  lang: python
  entry: gmail_get_message.py
connections:
  gmail:
    kind: http
    base_url: https://gmail.googleapis.com
    auth: bearer
    secret: GOOGLE_ACCESS_TOKEN
card:
  description: Read one Gmail message as its sender, recipients, subject, time and text, with a Google sign-in, like n8n's Gmail node.
  usage:
    - component
  title: Gmail get message
  intended_use:
    - Reading each email an automation finds, so Claude or a check can work on its text.
  limitations:
    - Needs the `https://www.googleapis.com/auth/gmail.readonly` scope.
    - Reads the text body only. Attachments, such as a PDF invoice, are not read.
  task_tags:
    - read
  domain_tags:
    - gmail
    - google
    - email
  field: Data processing / Integration / Messaging
---

# Gmail get message

Reads the message whose `id` is in `message` with Gmail's
[`users.messages.get`](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/get)
and returns it in `email`:

```json
{"id": "19af3c2e5d7b1307", "thread_id": "19af3c2e5d7b1307",
 "from": "Juniper Print & Pack <accounts@juniper-print.example>",
 "to": "ap@example.com", "subject": "Juniper Print & Pack: invoice INV-3307",
 "received": "2026-12-07T16:40:00Z", "body": "Hi, …"}
```

`message` is one item from Gmail list messages, or any object with an `id`.
`received` is when Gmail received the message, in UTC. `body` is the first
plain-text part, or the first HTML part as HTML when the message has no
plain text.

## Set up

Sign in with the `https://www.googleapis.com/auth/gmail.readonly` scope and
set the `GOOGLE_ACCESS_TOKEN` secret to the credential, as
[Gmail list messages](../gmail-list-messages/) says. A preset or a test case
can point the `gmail` connection at a stand-in server.
