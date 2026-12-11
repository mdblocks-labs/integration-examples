"""whatsapp_read_message.py — the one text message in a WhatsApp webhook delivery."""

from mdb import Decline


def run(event):
    found = []
    for entry in event.get("entry", []):
        for change in entry.get("changes", []):
            value = change.get("value", {})
            names = {c["wa_id"]: c.get("profile", {}).get("name", "") for c in value.get("contacts", [])}
            for message in value.get("messages", []):
                found.append((message, names.get(message["from"], "")))
    if not found:
        raise Decline("the delivery holds no message, such as a delivery or read receipt")
    if len(found) != 1:
        raise ValueError(f"the delivery holds {len(found)} messages; this block reads exactly one")
    message, name = found[0]
    if message["type"] != "text":
        raise ValueError(f"the message is of type {message['type']}; this block reads text messages")
    text = message["text"]["body"]
    return {"message": {"id": message["id"], "from": message["from"], "name": name, "text": text,
                        "timestamp": message["timestamp"]}, "text": text}
