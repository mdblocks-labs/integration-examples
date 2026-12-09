"""message.py — the Slack text for a WhatsApp message a person should answer."""


def run(ticket):
    lines = [f":speech_balloon: {ticket['name'] or 'A customer'} (+{ticket['from']}) needs an answer on WhatsApp",
             f"> {ticket['text']}",
             f"Draft: {ticket['reply']}",
             f"Not sent: {ticket['reason']}"]
    lines += [f"Source: {url}" for url in ticket["sources"]]
    return {"message": {"text": "\n".join(lines)}}
