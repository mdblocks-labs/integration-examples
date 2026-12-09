"""check.py — the problems with one invoice, and whether to alert or schedule its payment."""
from datetime import date


def cents(value):
    return round(value * 100)


def run(invoice, email, orders):
    problems = [f"no {field.replace('_', ' ')} found" for field in ("invoice_number", "vendor", "po_number", "currency", "total", "due_date")
                if invoice.get(field) is None]
    total = invoice.get("total")
    line_total = sum(cents(item["amount"]) for item in invoice["line_items"]) / 100
    if total is not None and cents(line_total) != cents(total):
        problems.append(f"line items add up to {line_total:.2f}, the total says {total:.2f}")
    if invoice.get("due_date") is not None:
        try:
            date.fromisoformat(invoice["due_date"])
        except ValueError:
            problems.append(f"the due date {invoice['due_date']!r} is not a YYYY-MM-DD date")
    order = next((o for o in orders if o["po_number"] == invoice.get("po_number")), None)
    if invoice.get("po_number") is not None and order is None:
        problems.append(f"no open purchase order {invoice['po_number']}")
    if order is not None:
        if invoice.get("vendor") is not None and order["vendor"].casefold() != invoice["vendor"].casefold():
            problems.append(f"{order['po_number']} is {order['vendor']}'s, not {invoice['vendor']}'s")
        if total is not None and cents(order["amount"]) != cents(total):
            difference = (cents(total) - cents(order["amount"])) / 100
            problems.append(f"the total is {difference:+.2f} against {order['po_number']}'s {order['amount']:.2f}")
        if invoice.get("currency") is not None and order["currency"] != invoice["currency"]:
            problems.append(f"billed in {invoice['currency']}, ordered in {order['currency']}")
    finding = {key: invoice.get(key) for key in ("invoice_number", "vendor", "po_number", "currency", "total", "due_date")}
    finding |= {"line_total": line_total, "from": email.get("from"), "subject": email.get("subject"), "problems": problems}
    return {"finding": finding, "action": "alert" if problems else "schedule"}
