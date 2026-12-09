#!/bin/sh
# Runs every test case against tools/fake_services.py, with test tokens
# the fake server accepts, then the Gmail poll command and both routes of the
# invoice workflow. No request leaves this machine.
set -eu
cd "$(dirname "$0")/.."
python3 tools/fake_services.py 8765 &
server=$!
trap 'kill $server' EXIT
sleep 1
export SLACK_BOT_TOKEN=xoxb-test NOTION_TOKEN=ntn_test WHATSAPP_TOKEN=whatsapp-test \
  ANTHROPIC_API_KEY=sk-ant-test HTTP_REQUEST_TOKEN=http-test GOOGLE_ACCESS_TOKEN=google-test
status=0
for block in blocks/*/ invoice-email-check/ support-bot/; do
  mdb test "$block" --allow-io "$@" || status=1
done

# The poll command: a baseline, then a poll that has seen the older invoice.
poll() {
  printf '%s\n' "$1" | python3 blocks/gmail-list-messages/gmail_list_messages.py --query subject:invoice --base-url http://127.0.0.1:8765
}
expect() {
  if [ "$2" = "$3" ]; then echo "pass         $1"; else echo "fail         $1: got $2"; status=1; fi
}
expect "gmail poll baseline" "$(poll '{"version": 1, "automation": "invoice-email-check:new-invoice", "baseline": true, "cursor": null}')" \
  '{"items": [{"id": "19af2b9c41e02041", "data": {"id": "19af2b9c41e02041", "threadId": "19af2b9c41e02041"}}, {"id": "19af3c2e5d7b1307", "data": {"id": "19af3c2e5d7b1307", "threadId": "19af3c2e5d7b1307"}}], "cursor": {"seen": ["19af3c2e5d7b1307", "19af2b9c41e02041"]}}'
expect "gmail poll new mail" "$(poll '{"version": 1, "automation": "invoice-email-check:new-invoice", "baseline": false, "cursor": {"seen": ["19af2b9c41e02041"]}}')" \
  '{"items": [{"id": "19af3c2e5d7b1307", "data": {"id": "19af3c2e5d7b1307", "threadId": "19af3c2e5d7b1307"}}], "cursor": {"seen": ["19af3c2e5d7b1307", "19af2b9c41e02041"]}}'
if poll '{"version": 1, "automation": "invoice-email-check:new-invoice", "baseline": false, "cursor": {"seen": ["0000000000000000"]}}' >/dev/null 2>&1; then
  echo "fail         gmail poll with no seen message left: it succeeded"; status=1
else
  echo "pass         gmail poll with no seen message left"
fi

# Each route of the invoice workflow, from a Gmail message to its outcome.
route() {
  mdb run invoice-email-check --preset invoice-email-check/presets/offline.yaml --in "message=invoice-email-check/samples/$1.json" 2>&1
}
for case in inv-2041:schedule inv-3307:alert; do
  sample=${case%:*} other=${case#*:}
  if out=$(route "$sample") && printf '%s' "$out" | grep -q "route did not choose $other"; then
    echo "pass         invoice-email-check with $sample"
  else
    printf '%s\n' "$out"; echo "fail         invoice-email-check with $sample"; status=1
  fi
done
exit $status
