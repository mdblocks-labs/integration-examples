---
mdblocks: 1
kind: leaf
execution: io
ports:
  in:
    document: Json
    schema: Json
  out:
    data: Json
params:
  instructions:
    dtype: string
    default: "The document is a week's notes about a software project. Draft one post for each network from the notes alone, in a plain, friendly voice, with no claim the notes do not make and no hashtags or emoji. X: one or two sentences and the link, at most 260 characters counting the link as 23. LinkedIn: plain text without Markdown, 600 to 1,300 characters, in short paragraphs, ending with the link. Reddit: a title that says what changed, at most 200 characters, and a Markdown body that explains it to developers and ends with the link, not an advertisement."
  model:
    dtype: string
    default: "claude-opus-5-5"
  effort:
    dtype: string
    default: "medium"
env:
  requires_python: ">=3.11"
  python:
    - "anthropic>=2.18"
code:
  lang: python
  entry: claude_extract_json.py
connections:
  anthropic:
    kind: http
    base_url: https://api.anthropic.com
    auth: bearer
    secret: ANTHROPIC_API_KEY
card:
  description: Turn an email, a message or any text into JSON that matches a schema you give, with Claude and an Anthropic API key. Structured output, like n8n's Information Extractor.
  usage:
    - component
  title: Claude extract to JSON
  intended_use:
    - Reading invoices, orders, forms and support emails into fields a later block can check.
  limitations:
    - "The schema must be one that Claude's structured outputs accept, with every object closed by `additionalProperties: false`."
    - Claude can misread a document. Check what matters, such as totals, in a block after this one.
    - Each run sends the document to Anthropic's API and is billed to the key's account.
  task_tags:
    - extract
  domain_tags:
    - llm
    - claude
  field: Data processing / Tables / Extraction
---

# Claude extract to JSON

Sends `document` to Claude with `instructions` and returns `data`, a JSON
value that matches `schema`. Claude's
[structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)
hold the answer to the schema, so `data` always parses and has the fields the
schema requires.

`document` is a string or any JSON value, such as an email with `from`,
`subject` and `body`. `schema` is a JSON Schema for one object:

```json
{"type": "object", "additionalProperties": false,
 "required": ["invoice_number", "total"],
 "properties": {"invoice_number": {"type": ["string", "null"]},
                "total": {"type": ["number", "null"]}}}
```

## Settings

- `model`: `claude-opus-5-5`, Claude Opus 5.5. `claude-sonnet-5-5` or
  `claude-haiku-5-5` cost less for simple documents.
- `effort`: `low`, `medium`, `high`, `xhigh` or `max`; how hard Claude
  thinks before it answers. `medium` suits most extraction.
- `instructions`: what to extract and how to treat what is missing.

If Claude declines the document, the request is retried once on the model
Anthropic recommends for that case; if that also declines, the run fails
and says so.

## Set up

Create an API key in the Claude Console and put it in the
`ANTHROPIC_API_KEY` secret. A preset or a test case can point the
`anthropic` connection at a stand-in server.
