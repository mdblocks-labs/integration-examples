---
mdblocks: 1
kind: leaf
execution: io
approval: required
target: x
ports:
  in:
    post: Json
  out:
    posted: Json
params:
  timeout_s:
    dtype: int
    default: 30
env:
  requires_python: ">=3.11"
code:
  lang: python
  entry: x_create_post.py
connections:
  x:
    kind: http
    base_url: https://api.x.com
    auth: bearer
    secret: X_ACCESS_TOKEN
card:
  description: Publish a post on X as the signed-in account, with an X sign-in, like n8n's X node.
  usage:
    - component
  title: X create post
  intended_use:
    - Announcements and weekly updates a workflow drafts, posted as your own account.
  limitations:
    - Needs the `tweet.write` scope; mdBlocks adds `tweet.read`, `users.read` and `offline.access` at sign-in.
    - A post has at most 280 characters unless the account has X Premium. X counts each link as 23.
    - Publishes on every run. Running it twice posts twice, or X refuses the second as a duplicate.
  task_tags:
    - publish
  domain_tags:
    - x
    - social-media
  field: Data processing / Integration / Messaging
---

# X create post

Publishes `post` with X's
[`POST /2/tweets`](https://docs.x.com/x-api/posts/create-post) and returns
its `id`, `text` and `url` in `posted`.

`post` is the call's JSON body. It needs `text`, and may carry any other
field the call takes, such as `reply` or `poll`:

```json
{"text": "This week: a weekly social-post workflow, with an approval step."}
```

X answers a refused post with an HTTP error. The block raises with X's
reason, such as a duplicate post or text that is too long, so the run fails.

## Set up

Create an app in the X developer portal with OAuth 2.0 turned on, and sign
in with the `tweet.write` scope, as
[Connect Google and X accounts](https://mdblocks.com/docs/get-started/configuration/connect-google-and-x)
says:

```sh
mdb credentials add x --name x --client-id <id> --scope tweet.write
```

Set the `X_ACCESS_TOKEN` secret to `credential://x`. A preset or a test
case can point the `x` connection at a stand-in server.
