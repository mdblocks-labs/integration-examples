---
mdblocks: 1
kind: leaf
execution: io
ports:
  in:
    request: Json
  out:
    response: Json
params:
  fail_on_status:
    dtype: bool
    default: true
  timeout_s:
    dtype: int
    default: 30
env:
  requires_python: ">=3.11"
code:
  lang: python
  entry: http_request.py
connections:
  api:
    kind: http
    auth: bearer
    secret: HTTP_REQUEST_TOKEN
card:
  description: Call any HTTP or REST API and get the status, headers and body back, like n8n's HTTP Request node. Sends a bearer token from a secret.
  usage:
    - component
  title: HTTP request
  intended_use:
    - Calling a service that has no block of its own, such as a webhook URL or an internal API.
  limitations:
    - One request per run; it does not follow pagination.
    - Sends the token as a bearer token. An API that wants another header takes it in `headers`, which a run records.
  task_tags:
    - fetch
    - notify
  domain_tags:
    - http
  field: Data processing / Integration / Messaging
---

# HTTP request

Sends the request `request` describes and returns the answer in `response`:
`status`, `headers` and `body`, which is parsed JSON when the server sends
JSON and text otherwise.

```json
{"method": "POST", "url": "https://example.com/hooks/orders",
 "headers": {"X-Source": "mdblocks"}, "query": {"dry_run": "1"},
 "json": {"order": "A-1001"}}
```

| Key | Meaning |
|---|---|
| `url` | required |
| `method` | `GET` when absent |
| `headers` | extra headers |
| `query` | added to the URL's query string |
| `json` | a JSON body, sent with `Content-Type: application/json` |
| `body` | a text body, for anything else |

The `HTTP_REQUEST_TOKEN` secret is sent as `Authorization: Bearer <token>`
unless `headers` has its own `Authorization`. For an API that needs no
token, set the secret to an empty value; a run refuses to start while it is
not set at all. Keep tokens in the secret rather than in `headers`: a secret
is never written to the run record.

With `fail_on_status` on, a status of 400 or more fails the run with the
first part of the body. Turn it off to handle errors downstream.
