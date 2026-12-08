"""row.py — the Notion database row for a clean invoice."""


def text(value):
    return [{"text": {"content": value}}]


def run(finding):
    return {"page": {"properties": {
        "Name": {"title": text(finding["invoice_number"])},
        "Vendor": {"rich_text": text(finding["vendor"])},
        "PO": {"rich_text": text(finding["po_number"])},
        "Amount": {"number": finding["total"]},
        "Currency": {"select": {"name": finding["currency"]}},
    }}}
