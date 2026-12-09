---
mdblocks: 1
kind: leaf
execution: io
approval: required
target: reddit
ports:
  in:
    post: Json
  out:
    posted: Json
params:
  subreddit:
    dtype: string
    default: ""
  user_agent:
    dtype: string
    default: ""
  timeout_s:
    dtype: int
    default: 30
env:
  requires_python: ">=3.11"
code:
  lang: python
  entry: reddit_submit_post.py
connections:
  reddit:
    kind: http
    base_url: https://oauth.reddit.com
    auth: bearer
    secret: REDDIT_ACCESS_TOKEN
card:
  description: Submit a text or link post to a subreddit as the signed-in Reddit account, with a Reddit sign-in, like n8n's Reddit node.
  usage:
    - component
  title: Reddit submit post
  intended_use:
    - Sharing a weekly update or a link in a subreddit whose rules allow it.
  limitations:
    - Needs the `submit` scope and a Reddit app that Reddit has approved; mdBlocks adds `identity` at sign-in.
    - Subreddits set their own rules on links, flair and self-promotion; a post that breaks them is refused or removed.
    - Publishes on every run. Running it twice posts twice.
  task_tags:
    - publish
  domain_tags:
    - reddit
    - social-media
  field: Data processing / Integration / Messaging
---

# Reddit submit post

Submits `post` to the `subreddit` setting with Reddit's
[`POST /api/submit`](https://www.reddit.com/dev/api#POST_api_submit) and
returns its `id` (a `t3_` name) and `url` in `posted`.

`post` has a `title` of up to 300 characters and either `text`, for a text
post in Markdown, or `url`, for a link post:

```json
{"title": "A weekly social-post workflow in mdBlocks", "text": "We added an example that drafts..."}
```

Reddit answers a refused post with HTTP 200 and a list of errors. The block
raises with Reddit's error codes, such as `SUBREDDIT_NOEXIST` or
`RATELIMIT`, so the run fails instead of reporting a post that was never
made.

## Settings

- `subreddit`: the subreddit's name, such as `mdblocks` or `r/mdblocks`.
- `user_agent`: Reddit refuses calls without a User-Agent that names the
  app and its owner, in the form
  `<platform>:<app id>:<version> (by /u/<username>)`, for example
  `script:weekly-posts:1.0 (by /u/yourname)`. The block refuses to run
  without one.

## Set up

1. Reddit approves each app that uses its Data API. Register an
   **installed app** at `https://www.reddit.com/prefs/apps` with the redirect
   URL `http://127.0.0.1:8976/callback`, and wait for Reddit's approval.
2. Sign in with the `submit` scope:

   ```sh
   mdb credentials add reddit --name reddit --client-id <id> --scope submit
   ```

3. Set the `REDDIT_ACCESS_TOKEN` secret to `credential://reddit`.

A preset or a test case can point the `reddit` connection at a stand-in
server.
