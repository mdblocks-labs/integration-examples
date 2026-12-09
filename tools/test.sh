#!/bin/sh
# Runs every test case against tools/fake_services.py, with test tokens
# the fake server accepts. No request leaves this machine.
set -eu
cd "$(dirname "$0")/.."
python3 tools/fake_services.py 8765 &
server=$!
trap 'kill $server' EXIT
sleep 1
export SLACK_BOT_TOKEN=xoxb-test NOTION_TOKEN=ntn_test WHATSAPP_TOKEN=whatsapp-test \
  ANTHROPIC_API_KEY=sk-ant-test HTTP_REQUEST_TOKEN=http-test
status=0
for block in blocks/*/ invoice-email-check/ support-bot/; do
  mdb test "$block" --allow-io "$@" || status=1
done
exit $status
