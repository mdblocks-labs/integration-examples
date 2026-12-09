---
mdblocks: 1
kind: leaf
execution: io
approval: required
target: linkedin
ports:
  in:
    post: Json
  out:
    posted: Json
params:
  visibility:
    dtype: string
    default: "PUBLIC"
  linkedin_version:
    dtype: string
    default: "202609"
  timeout_s:
    dtype: int
    default: 30
env:
  requires_python: ">=3.11"
code:
  lang: python
  entry: linkedin_create_post.py
connections:
  linkedin:
    kind: http
    base_url: https://api.linkedin.com
    auth: bearer
    secret: LINKEDIN_ACCESS_TOKEN
card:
  description: Publish a text post on LinkedIn as the signed-in member, with a LinkedIn sign-in, like n8n's LinkedIn node.
  usage:
    - component
  title: LinkedIn create post
  intended_use:
    - Announcements and weekly updates a workflow drafts, posted to your own LinkedIn feed.
  limitations:
    - Needs the `w_member_social` scope from the Share on LinkedIn product; mdBlocks adds `openid` and `profile` at sign-in.
    - Posts as a member, not as a company page, and text only, up to 3,000 characters.
    - LinkedIn gives no refresh token, so the sign-in lasts 60 days and must then be added again.
    - Publishes on every run. Running it twice posts twice.
  task_tags:
    - publish
  domain_tags:
    - linkedin
    - social-media
  field: Data processing / Integration / Messaging
---

# LinkedIn create post

Publishes a text post with LinkedIn's
[Posts API](https://learn.microsoft.com/en-us/linkedin/marketing/community-management/shares/posts-api)
as the member who signed in, and returns its `id` (a `urn:li:share:` URN)
and `url` in `posted`.

`post` holds the text, which is plain text:

```json
{"text": "This week we added a weekly social-post workflow to mdBlocks."}
```

LinkedIn reads post text as markup, where characters such as `#`, `@`,
`(` and `_` mean mentions and formatting, and a post with one of them
unescaped is cut short. The block escapes them all, so the text appears as
written; a `#word` shows as text, not as a hashtag.

The block first asks LinkedIn's `userinfo` who signed in, to name the post's
author.

## Settings

- `visibility`: `PUBLIC`, anyone on LinkedIn, or `CONNECTIONS`, the
  member's connections only.
- `linkedin_version`: the API version sent as `LinkedIn-Version`, in
  `YYYYMM` form. LinkedIn keeps each version for about a year; move it
  forward when LinkedIn retires it.

## Set up

1. Create an app at LinkedIn Developers, add the **Share on LinkedIn** and
   **Sign In with LinkedIn using OpenID Connect** products, and add
   `http://127.0.0.1:8976/callback` as a redirect URL.
2. Sign in with the `w_member_social` scope:

   ```sh
   mdb credentials add linkedin --name linkedin --client-id <id> --client-secret <secret> --scope w_member_social
   ```

3. Set the `LINKEDIN_ACCESS_TOKEN` secret to `credential://linkedin`.

LinkedIn gives a self-serve app no refresh token. The sign-in lasts 60 days;
`mdb credentials list` shows when it ends, and after that a run fails until
you add it again. A preset or a test case can point the `linkedin`
connection at a stand-in server.
