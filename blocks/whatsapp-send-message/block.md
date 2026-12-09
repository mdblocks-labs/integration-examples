---
mdblocks: 1
kind: leaf
execution: io
ports:
  in:
    message: Json
  out:
    sent: Json
params:
  phone_number_id:
    dtype: string
    default: ""
  graph_version:
    dtype: string
    default: "v23.0"
  timeout_s:
    dtype: int
    default: 30
env:
  requires_python: ">=3.11"
code:
  lang: python
  entry: whatsapp_send_message.py
connections:
  whatsapp:
    kind: http
    base_url: https://graph.facebook.com
    auth: bearer
    secret: WHATSAPP_TOKEN
card:
  description: Send a WhatsApp message through the WhatsApp Business Cloud API with a system-user token, like n8n's WhatsApp node.
  usage:
    - component
  title: WhatsApp send message
  intended_use:
    - Notifying a customer or a team member on WhatsApp from a workflow.
  limitations:
    - Free-form messages reach only people who wrote to the business number in the last 24 hours; anyone else needs an approved template message.
    - Sending needs a WhatsApp Business account, a registered phone number and a system-user token with `whatsapp_business_messaging`.
  task_tags:
    - notify
  domain_tags:
    - whatsapp
    - messaging
  field: Data processing / Integration / Messaging
---

# WhatsApp send message

Sends `message` with the Cloud API's
[messages](https://developers.facebook.com/docs/whatsapp/cloud-api/reference/messages)
endpoint from the business number `phone_number_id` names, and returns
WhatsApp's message ID and the recipient's WhatsApp ID in `sent`.

`message` is the endpoint's JSON body without `messaging_product`, which the
block adds. A text message:

```json
{"to": "15551234567", "type": "text", "text": {"body": "Your order shipped."}}
```

A template message, for someone who has not written in the last 24 hours:

```json
{"to": "15551234567", "type": "template",
 "template": {"name": "order_update", "language": {"code": "en_US"}}}
```

## Set up

1. In Meta's App Dashboard, add WhatsApp to a business app and register a
   phone number. Copy its **Phone number ID** into `phone_number_id`.
2. In Business Settings, create a system user, give it the app and the
   WhatsApp account, and generate a token with `whatsapp_business_messaging`.
   Put it in the `WHATSAPP_TOKEN` secret.

`graph_version` is the Graph API version in the URL. A refused message fails
the run with Meta's error message, such as a recipient outside the 24-hour
window. A preset or a test case can point the `whatsapp` connection at a
stand-in server.
