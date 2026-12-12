#!/bin/sh
# Runs every test case against tools/fake_services.py, with test tokens
# the fake server accepts, then the Gmail poll command, both routes of the
# invoice workflow and the weekly social posts up to their approval. No request
# leaves this machine.
set -eu
cd "$(dirname "$0")/.."
python3 tools/fake_services.py 8765 &
server=$!
# The social posts' targets live in a scratch data folder, not yours.
scratch=$(mktemp -d)
trap 'kill $server; rm -rf "$scratch"' EXIT
sleep 1
export SLACK_BOT_TOKEN=xoxb-test NOTION_TOKEN=ntn_test WHATSAPP_TOKEN=whatsapp-test \
  ANTHROPIC_API_KEY=sk-ant-test HTTP_REQUEST_TOKEN=http-test GOOGLE_ACCESS_TOKEN=google-test \
  X_ACCESS_TOKEN=x-test LINKEDIN_ACCESS_TOKEN=linkedin-test REDDIT_ACCESS_TOKEN=reddit-test \
  XDG_DATA_HOME="$scratch/data"
mkdir -p "$XDG_DATA_HOME"
# Targets are kept per project folder, so the copy below adds its own.
add_targets() {
  for target in x linkedin reddit; do
    secret=$(printf '%s_ACCESS_TOKEN' "$target" | tr a-z A-Z)
    mdb targets add "$target" --destination "$target (stand-in)" --secret "$secret" >/dev/null
  done
}
add_targets
status=0
for block in blocks/*/ invoice-email-check/ social-posts/ support-bot/; do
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

# A WhatsApp read receipt reaches the support bot's webhook too: it declines and sends nothing.
if out=$(mdb run support-bot --preset support-bot/presets/offline.yaml --in event=support-bot/samples/read-receipt.json 2>&1) &&
  printf '%s' "$out" | grep -q " 10 skipped "; then
  echo "pass         support-bot with a read receipt"
else
  printf '%s\n' "$out"; echo "fail         support-bot with a read receipt"; status=1
fi

# The social posts: drafted up to `fit`, refused when run by hand, and waiting
# for one decision when an automation runs them. A copy of the project runs
# the automation with the offline preset, so this checkout keeps no state.
offline="--preset social-posts/presets/offline.yaml"
if out=$(mdb run social-posts $offline --to fit --allow-io 2>&1); then
  echo "pass         social-posts drafted"
else
  printf '%s\n' "$out"; echo "fail         social-posts drafted"; status=1
fi
if out=$(mdb run social-posts $offline 2>&1) || ! printf '%s' "$out" | grep -q L829; then
  printf '%s\n' "$out"; echo "fail         social-posts run by hand: not refused"; status=1
else
  echo "pass         social-posts run by hand is refused"
fi
mkdir "$scratch/project"
mkdir "$scratch/project/.mdblocks"
cp .mdblocks/project.toml "$scratch/project/.mdblocks/"
cp -R tools social-posts "$scratch/project/"
sed 's#presets/weekly.yaml#presets/offline.yaml#' social-posts/automations/weekly.yaml > "$scratch/project/social-posts/automations/weekly.yaml"
(
  cd "$scratch/project"
  add_targets
  mdb automations enable social-posts:weekly >/dev/null
  mdb automations run social-posts:weekly >/dev/null
  mdb automations start >/dev/null 2>&1 &
  supervisor=$!
  for _ in $(seq 1 90); do
    mdb approvals list --json | grep -q '"pending"' && break
    sleep 2
  done
  kill $supervisor
  mdb approvals list
) > "$scratch/approvals.txt" 2>&1
if grep -q "pending  linkedin to linkedin, reddit to reddit, x to x" "$scratch/approvals.txt"; then
  echo "pass         social-posts automation waits for one decision"
else
  cat "$scratch/approvals.txt"; echo "fail         social-posts automation waits for one decision"; status=1
fi
exit $status
