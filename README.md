# Example mdBlocks integration blocks

mdBlocks blocks that call Slack, Notion, WhatsApp, the Claude API and any
HTTP API with a token kept in a secret, and workflows that use them. Each
block is one Python file with no dependency beyond the standard library,
except the Claude block, which uses Anthropic's SDK.

| Block | What it does | Secret |
|---|---|---|
| [Slack post message](blocks/slack-post-message/) | Posts a message to a channel with `chat.postMessage` | `SLACK_BOT_TOKEN` |
| [Notion create page](blocks/notion-create-page/) | Adds a row to a database, or a page under a page | `NOTION_TOKEN` |
| [Notion search](blocks/notion-search/) | Finds pages by title and returns their text | `NOTION_TOKEN` |
| [WhatsApp send message](blocks/whatsapp-send-message/) | Sends a text or template message with the Cloud API | `WHATSAPP_TOKEN` |
| [WhatsApp read message](blocks/whatsapp-read-message/) | Reads the text message out of a webhook delivery | none |
| [Claude extract to JSON](blocks/claude-extract-json/) | Reads an email or any text into JSON that matches a schema | `ANTHROPIC_API_KEY` |
| [HTTP request](blocks/http-request/) | Calls any HTTP API and returns status, headers and body | `HTTP_REQUEST_TOKEN` |

| Workflow | What it does |
|---|---|
| [Invoice email check](invoice-email-check/) | Reads an invoice email with Claude, checks the line items and the purchase order, then posts a Slack alert or adds a Notion row |
| [WhatsApp support bot](support-bot/) | Answers a WhatsApp message from Notion help pages with Claude, or hands it to a person in Slack |

Google, LinkedIn and X blocks need an OAuth sign-in rather than a token, and
are not here yet.

## Try the workflow without accounts

You need [mdBlocks](https://mdblocks.com) and [uv](https://docs.astral.sh/uv/).
`tools/fake_services.py` answers like Slack, Notion, WhatsApp and the Claude
API on this machine, so nothing is sent anywhere:

```sh
python3 tools/fake_services.py &
export SLACK_BOT_TOKEN=xoxb-test NOTION_TOKEN=ntn_test ANTHROPIC_API_KEY=sk-ant-test
mdb run invoice-email-check --preset invoice-email-check/presets/offline.yaml
```

To use your own accounts, follow the workflow's page.

## Use a block in your project

Copy the block's folder into your workflow and `import` it in the
workflow's `block.md`. Set its secret, then its settings in a preset. Each
block's page lists its settings and how to get its token.

## Tests

Each block has test cases in its `tests/` folder. `tools/test.sh` starts the
stand-in server, sets test tokens and runs them all:

```sh
tools/test.sh
```

Claude's answers come from `tools/recordings/`, one file per request. They
are written by hand in the shape the API returns, not captured from the
API. A test whose request changes fails and names the file it looked for.

The sample invoices and purchase orders are invented.

## Licence

MIT. See [LICENSE](LICENSE).
