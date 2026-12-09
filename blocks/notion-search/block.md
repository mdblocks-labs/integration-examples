---
mdblocks: 1
kind: leaf
execution: io
ports:
  in:
    search: Json
  out:
    pages: Json
params:
  max_pages:
    dtype: int
    default: 3
  notion_version:
    dtype: string
    default: "2022-06-28"
  base_url:
    dtype: string
    default: "https://api.notion.com"
  timeout_s:
    dtype: int
    default: 30
env:
  requires_python: ">=3.11"
code:
  lang: python
  entry: notion_search.py
secrets:
  - NOTION_TOKEN
card:
  description: Find Notion pages whose titles match a query and return their text, with an internal integration token, like n8n's Notion search.
  usage:
    - component
  title: Notion search
  intended_use:
    - Giving Claude the help pages, FAQs or notes that answer a question.
  limitations:
    - Notion's search matches page titles, not what the pages say. Search for words a title would hold, such as "refund".
    - Only pages shared with the integration are found.
    - Reads each page's first 100 top-level blocks of text; tables, nested blocks and files are left out.
  task_tags:
    - search
  domain_tags:
    - notion
  field: Data processing / Integration / Databases
---

# Notion search

Searches the pages shared with the integration with Notion's
[search](https://developers.notion.com/reference/post-search) endpoint,
then reads each page's text with
[retrieve block children](https://developers.notion.com/reference/get-block-children).
Returns at most `max_pages` pages in `pages`, best match first:

```json
[{"id": "…", "url": "https://www.notion.so/…", "title": "Refunds and returns",
  "text": "You can return any item within 30 days…"}]
```

`search` is the search endpoint's JSON body, such as `{"query": "refund"}`.
The block adds the filter for pages and the page size. An empty query
returns every shared page, up to `max_pages`. No match gives an empty list,
not an error.

`text` joins the page's paragraphs, headings, list items, to-dos, toggles,
quotes and callouts, one per line.

## Set up

1. Create an internal integration at notion.so/profile/integrations and copy
   its secret into the `NOTION_TOKEN` secret. It needs the **Read content**
   capability.
2. Open each page to search, or the page above them, choose **Connections**
   in its `•••` menu and add the integration.

`base_url` exists so the tests can point the block at a stand-in server;
leave it at `https://api.notion.com`.
