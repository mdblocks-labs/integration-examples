"""message.py — the WhatsApp reply to the customer."""


def run(ticket):
    return {"message": {"to": ticket["from"], "type": "text", "text": {"body": ticket["reply"]}}}
