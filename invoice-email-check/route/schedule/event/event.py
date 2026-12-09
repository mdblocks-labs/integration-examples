"""event.py — the all-day Calendar event on a clean invoice's due date."""
from datetime import date, timedelta


def run(finding):
    due = date.fromisoformat(finding["due_date"])
    return {"event": {
        "summary": f"Pay {finding['invoice_number']}: {finding['total']:.2f} {finding['currency']} to {finding['vendor']}",
        "description": f"Purchase order {finding['po_number']}. Email “{finding['subject']}” from {finding['from']}.",
        "start": {"date": due.isoformat()},
        "end": {"date": (due + timedelta(days=1)).isoformat()},
        "transparency": "transparent",
    }}
