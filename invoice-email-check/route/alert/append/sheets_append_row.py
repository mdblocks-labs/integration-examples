"""sheets_append_row.py — append one row to a Google Sheets tab."""
import json
import os
import urllib.error
import urllib.parse
import urllib.request


def run(row, spreadsheet_id, range, timeout_s):
    api = json.loads(os.environ["MDB_CONNECTION_SHEETS"])
    if not spreadsheet_id:
        raise ValueError("no spreadsheet: set the `spreadsheet_id` setting")
    if not isinstance(row, list):
        raise ValueError("`row` must be a list of cell values")
    # RAW stores each value as given, so text from an email can never become a formula.
    query = urllib.parse.urlencode({"valueInputOption": "RAW", "insertDataOption": "INSERT_ROWS"})
    request = urllib.request.Request(
        f"{api['base_url'].rstrip('/')}/v4/spreadsheets/{urllib.parse.quote(spreadsheet_id, safe='')}"
        f"/values/{urllib.parse.quote(range, safe='')}:append?{query}",
        data=json.dumps({"values": [row]}).encode(),
        headers={"Authorization": f"Bearer {os.environ[api['secret']]}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout_s) as response:
            answer = json.loads(response.read())
    except urllib.error.HTTPError as error:
        detail = json.loads(error.read() or b"{}").get("error", {}).get("message", error.reason)
        raise RuntimeError(f"Google Sheets refused the row ({error.code}): {detail}") from None
    return {"appended": answer["updates"]}
