# Example mdBlocks integration blocks

mdBlocks blocks that call Slack, Notion, WhatsApp, Gmail, Google Sheets,
Google Calendar, X, LinkedIn, Reddit, the Claude API and any HTTP API, and
workflows that use them. Each block is one Python file with no dependency beyond the standard
library, except the Claude block, which uses Anthropic's SDK.

| Block | What it does | Secret |
|---|---|---|
| [Slack post message](blocks/slack-post-message/) | Posts a message to a channel with `chat.postMessage` | `SLACK_BOT_TOKEN` |
| [Notion create page](blocks/notion-create-page/) | Adds a row to a database, or a page under a page | `NOTION_TOKEN` |
| [Notion search](blocks/notion-search/) | Finds pages by title and returns their text | `NOTION_TOKEN` |
| [WhatsApp send message](blocks/whatsapp-send-message/) | Sends a text or template message with the Cloud API | `WHATSAPP_TOKEN` |
| [WhatsApp read message](blocks/whatsapp-read-message/) | Reads the text message out of a webhook delivery | none |
| [Gmail list messages](blocks/gmail-list-messages/) | Lists the messages that match a search; also polls for new ones | `GOOGLE_ACCESS_TOKEN` |
| [Gmail get message](blocks/gmail-get-message/) | Reads one message's sender, subject, time and text | `GOOGLE_ACCESS_TOKEN` |
| [Google Sheets append row](blocks/sheets-append-row/) | Adds a row to the bottom of a tab | `GOOGLE_ACCESS_TOKEN` |
| [Google Calendar create event](blocks/calendar-create-event/) | Creates an event, such as a reminder on a due date | `GOOGLE_ACCESS_TOKEN` |
| [X create post](blocks/x-create-post/) | Publishes a post as the signed-in account | `X_ACCESS_TOKEN` |
| [LinkedIn create post](blocks/linkedin-create-post/) | Publishes a text post as the signed-in member | `LINKEDIN_ACCESS_TOKEN` |
| [Reddit submit post](blocks/reddit-submit-post/) | Submits a text or link post to a subreddit | `REDDIT_ACCESS_TOKEN` |
| [Claude extract to JSON](blocks/claude-extract-json/) | Reads an email or any text into JSON that matches a schema | `ANTHROPIC_API_KEY` |
| [HTTP request](blocks/http-request/) | Calls any HTTP API and returns status, headers and body | `HTTP_REQUEST_TOKEN` |

| Workflow | What it does |
|---|---|
| [Invoice email check](invoice-email-check/) | Reads each new invoice email in Gmail with Claude and checks it against the purchase order, then logs a problem to Google Sheets and Slack, or puts the due date on Google Calendar |
| [WhatsApp support bot](support-bot/) | Answers a WhatsApp message from Notion help pages with Claude, or hands it to a person in Slack |
| [Weekly social posts](social-posts/) | Drafts a post for X, LinkedIn and Reddit from the week's notes with Claude every Monday, and waits for a person to approve them |

The Google, X, LinkedIn and Reddit blocks need an OAuth sign-in rather than
a token: `mdb credentials add google` (or `x`, `linkedin`, `reddit`) signs in
once, and the block's secret set to `credential://<name>` gives each run a
fresh access token. See
[Connect Google and X accounts](https://mdblocks.com/docs/get-started/configuration/connect-google-and-x).

## Try the workflow without accounts

You need [mdBlocks](https://mdblocks.com) and [uv](https://docs.astral.sh/uv/).
`tools/fake_services.py` answers like Slack, Notion, WhatsApp, Gmail, Sheets,
Calendar, X, LinkedIn, Reddit and the Claude API on this machine, so nothing
is sent anywhere:

```sh
python3 tools/fake_services.py &
export GOOGLE_ACCESS_TOKEN=google-test SLACK_BOT_TOKEN=xoxb-test ANTHROPIC_API_KEY=sk-ant-test
mdb run invoice-email-check --preset invoice-email-check/presets/offline.yaml
```

To use your own accounts, follow the workflow's page.

## Use a block in your project

Copy the block's folder into your workflow and `import` it in the
workflow's `block.md`. Set its secret, then its settings in a preset. Each
block's page lists its settings and how to get its token.

## Tests

Each block has test cases in its `tests/` folder. `tools/test.sh` starts the
stand-in server, sets test tokens and runs them all, then the Gmail poll
command, both routes of the invoice workflow, and the weekly social posts up
to the decision they wait on:

```sh
tools/test.sh
```

Claude's answers come from `tools/recordings/`, one file per request. They
are written by hand in the shape the API returns, not captured from the
API. A test whose request changes fails and names the file it looked for.

The sample invoices, emails, purchase orders and posts are invented.

## Licence

MIT. See [LICENSE](LICENSE).
