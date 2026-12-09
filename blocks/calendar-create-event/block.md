---
mdblocks: 1
kind: leaf
execution: io
ports:
  in:
    event: Json
  out:
    created: Json
params:
  calendar_id:
    dtype: string
    default: "primary"
  timeout_s:
    dtype: int
    default: 30
env:
  requires_python: ">=3.11"
code:
  lang: python
  entry: calendar_create_event.py
connections:
  calendar:
    kind: http
    base_url: https://www.googleapis.com
    auth: bearer
    secret: GOOGLE_ACCESS_TOKEN
card:
  description: Create an event in a Google Calendar, such as a reminder on a payment's due date, with a Google sign-in, like n8n's Google Calendar node.
  usage:
    - component
  title: Google Calendar create event
  intended_use:
    - Putting dates a workflow finds, such as due dates and deadlines, on a calendar.
  limitations:
    - Needs the `https://www.googleapis.com/auth/calendar.events.owned` scope, which reaches the calendars the account owns.
    - Creates a new event on every run. Running it twice for the same date makes two events.
  task_tags:
    - schedule
  domain_tags:
    - google-calendar
    - google
  field: Data processing / Integration / Messaging
---

# Google Calendar create event

Creates `event` with Calendar's
[`events.insert`](https://developers.google.com/workspace/calendar/api/v3/reference/events/insert)
and returns its `id` and `url` in `created`.

`event` is an event resource. It needs `start` and `end`; an all-day event
uses dates, and its `end` is the day after it:

```json
{"summary": "Pay INV-3307", "start": {"date": "2026-12-21"}, "end": {"date": "2026-12-22"}}
```

`calendar_id` is `primary`, the account's own calendar, or another calendar's
ID from its settings page.

## Set up

Turn on the Google Calendar API for your OAuth client, and sign in with the
`https://www.googleapis.com/auth/calendar.events.owned` scope, as
[Connect Google and X accounts](https://mdblocks.com/docs/get-started/configuration/connect-google-and-x)
says. Set the `GOOGLE_ACCESS_TOKEN` secret to the credential. A preset or
a test case can point the `calendar` connection at a stand-in server.
