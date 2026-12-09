"""row.py — the Sheets row for an invoice that needs a look."""


def run(finding):
    values = [finding[key] for key in ("invoice_number", "vendor", "po_number", "total", "currency", "due_date")]
    values += ["; ".join(finding["problems"]), finding["from"], finding["subject"]]
    return {"row": ["" if value is None else value for value in values]}
