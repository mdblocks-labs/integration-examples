---
mdblocks: 1
kind: leaf
execution: io
ports:
  in:
    page: Json
  out:
    created: Json
params:
  database_id:
    dtype: string
    default: ""
  notion_version:
    dtype: string
    default: "2022-06-28"
  timeout_s:
    dtype: int
    default: 30
env:
  requires_python: ">=3.11"
code:
  lang: python
  entry: notion_create_page.py
connections:
  notion:
    kind: http
    base_url: https://api.notion.com
    auth: bearer
    secret: NOTION_TOKEN
card:
  description: Add a row to a Notion database, or a page under another page, with an internal integration token, like n8n's Notion node.
  usage:
    - component
  title: Notion create page
  intended_use:
    - Keeping a log of what a workflow did, one database row per record.
  limitations:
    - The database or page must be shared with the integration (Connections in its menu).
    - Property names and types must match the database exactly; Notion refuses the page otherwise.
  task_tags:
    - record
  domain_tags:
    - notion
  field: Data processing / Integration / Databases
---

# Notion create page

Creates one page with Notion's
[create a page](https://developers.notion.com/reference/post-page) endpoint
and returns its `id` and `url` in `created`.

`page` is the endpoint's JSON body: `properties`, and optionally `children`,
`icon` or `cover`. When it has no `parent`, the page goes into the database
the `database_id` setting names, so `properties` must use that database's
column names and types, for example:

```json
{"properties": {
  "Name": {"title": [{"text": {"content": "INV-2041"}}]},
  "Amount": {"number": 1840.5}
}}
```

## Set up

1. Create an internal integration at notion.so/profile/integrations and copy
   its secret into the `NOTION_TOKEN` secret.
2. Open the database, choose **Connections** in its `•••` menu and add the
   integration.
3. Copy the database ID, the 32 characters before `?v=` in its link, into
   `database_id`.

`notion_version` is sent as the `Notion-Version` header. A Notion error, such
as a property that does not exist, fails the run with Notion's message.
A preset or a test case can point the `notion` connection at a stand-in
server.
