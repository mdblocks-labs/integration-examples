# This week

- The invoice email check now starts from new Gmail mail: an automation polls
  the inbox every 5 minutes and runs the check once for each new invoice.
- Claude reads each invoice into fields. A Python block then checks that the
  line items add up and that the purchase order exists and matches the amount
  and currency.
- A clean invoice's due date goes on Google Calendar; a problem goes to
  Google Sheets and Slack.
- New blocks for Gmail, Google Sheets and Google Calendar. Sign in to Google
  once with `mdb credentials add google`, and each run gets a fresh access
  token.
- Link: https://github.com/mdblocks-labs/integration-examples
