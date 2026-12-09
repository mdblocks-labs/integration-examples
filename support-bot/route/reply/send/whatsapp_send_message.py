"""whatsapp_send_message.py — send one message with the WhatsApp Cloud API."""
import json
import os
import urllib.error
import urllib.request


def run(message, phone_number_id, graph_version, timeout_s):
    api = json.loads(os.environ["MDB_CONNECTION_WHATSAPP"])
    if not phone_number_id:
        raise ValueError("set `phone_number_id` to the business number's ID")
    if not message.get("to"):
        raise ValueError("the message needs `to`, the recipient's number with its country code")
    body = {"messaging_product": "whatsapp", **message}
    request = urllib.request.Request(
        f"{api['base_url'].rstrip('/')}/{graph_version}/{phone_number_id}/messages",
        data=json.dumps(body).encode(),
        headers={
            "Authorization": f"Bearer {os.environ[api['secret']]}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout_s) as response:
            answer = json.loads(response.read())
    except urllib.error.HTTPError as error:
        detail = json.loads(error.read() or b"{}").get("error", {}).get("message", error.reason)
        raise RuntimeError(f"WhatsApp refused the message ({error.code}): {detail}") from None
    return {"sent": {"message_id": answer["messages"][0]["id"], "wa_id": answer["contacts"][0]["wa_id"]}}
