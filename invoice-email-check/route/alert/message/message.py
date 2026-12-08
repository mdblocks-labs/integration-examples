"""message.py — the Slack text for an invoice that needs a look."""


def run(finding):
    name = finding["invoice_number"] or "An invoice"
    lines = [f":warning: {name} from {finding['vendor'] or finding['from']} needs a look"]
    lines += [f"• {problem}" for problem in finding["problems"]]
    lines.append(f"Email: “{finding['subject']}” from {finding['from']}")
    return {"message": {"text": "\n".join(lines)}}
