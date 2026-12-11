---
mdblocks: 1
kind: leaf
execution: transform
may_decline: true
ports:
  in:
    event: Json
  out:
    message: Json
    text: Json
env:
  requires_python: ">=3.11"
code:
  lang: python
  entry: whatsapp_read_message.py
card:
  description: Read the text message out of a WhatsApp Cloud API webhook delivery, with the sender's number and name.
  usage:
    - component
  title: WhatsApp read message
  intended_use:
    - The first step of a workflow that answers WhatsApp messages.
  limitations:
    - Reads text messages only. Images, voice notes and reactions fail the run.
    - A delivery with more than one message fails the run rather than dropping any.
  task_tags:
    - parse
  domain_tags:
    - whatsapp
    - messaging
  field: Data processing / Integration / Messaging
---

# WhatsApp read message

WhatsApp's Cloud API delivers each incoming message to a webhook as a
[`messages` notification](https://developers.facebook.com/docs/whatsapp/cloud-api/webhooks/payload-examples).
This block takes that body as `event` and returns the message in `message`:

```json
{"id": "wamid.…", "from": "15551234567", "name": "Ana Ruiz",
 "text": "Can I return the kettle?", "timestamp": "1765184400"}
```

`from` is the sender's number with its country code, ready for the `to` of
[WhatsApp send message](../whatsapp-send-message/). `name` is the name on
their WhatsApp profile, or empty. `text` is the message's text alone, for a
block that should not see the sender's number.

A delivery that holds no message, such as a delivery or read receipt,
declines: the run ends there as a success and nothing after this block runs.
WhatsApp posts these receipts to the same webhook as messages. A delivery
with more than one message, or a message that is not text, fails the run and
says which.
