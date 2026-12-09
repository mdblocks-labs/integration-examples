"""decide.py — reply on WhatsApp, or hand the message to a person."""


def run(message, draft, pages):
    action = "reply" if draft["confidence"] == "high" and pages else "escalate"
    ticket = {"from": message["from"], "name": message["name"], "text": message["text"],
            "reply": draft["reply"], "confidence": draft["confidence"], "reason": draft["reason"],
            "sources": [p["url"] for p in pages]}
    return {"ticket": ticket, "action": action}
