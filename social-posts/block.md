---
mdblocks: 1
kind: composite
ports:
  in:
    notes: Bytes
    schema: Json
card:
  description: Draft a weekly post for X, LinkedIn and Reddit from your notes with Claude, then publish each one a person approves.
  usage:
    - workflow
  title: Weekly social posts
  domain_tags:
    - social-media
    - x
    - linkedin
    - reddit
  field: Data processing / Integration / Messaging
---

# Weekly social posts

**What should we post this week?** Every Monday at 9:00 an automation reads
[`this-week.md`](this-week.md), the notes you keep during the week, and
`brief` hands them to Claude as text. Claude drafts one post per network into
the fields [`posts.schema.json`](posts.schema.json) describes, and `fit`
checks each against its network's limits, which Claude is not trusted to
count.

`x`, `linkedin` and `reddit` publish the posts, and each is a protected
action: it declares `approval: required`, so a scheduled run stops before
any of them and waits for a person. One decision lists all three; you can
approve all of them, some of them or none.

```mdb-wire
import brief
import draft
import fit
import x
import linkedin
import reddit

@in.notes -> brief.notes
brief.document -> draft.document
@in.schema -> draft.schema
draft.data -> fit.draft
fit.x -> x.post
fit.linkedin -> linkedin.post
fit.reddit -> reddit.post
```

## Where the material comes from

The posts are drafted from one file, `this-week.md`, which you edit during
the week: what shipped, what changed, and a link. The automation reads it as
it is on Monday morning. If you leave it as it was, Claude drafts the same
news again, and the approval is where you catch it; X also refuses a post
identical to a recent one.

## Try it without accounts

`presets/offline.yaml` points every service at a stand-in server on this
machine that answers like Claude, X, LinkedIn and Reddit. Register the three
targets the posting blocks name once, then draft the posts. From the
repository root:

```sh
python3 tools/fake_services.py &
export ANTHROPIC_API_KEY=sk-ant-test
mdb targets add x --destination "X" --secret X_ACCESS_TOKEN
mdb targets add linkedin --destination "LinkedIn" --secret LINKEDIN_ACCESS_TOKEN
mdb targets add reddit --destination "r/mdblocks" --secret REDDIT_ACCESS_TOKEN
mdb run social-posts --preset social-posts/presets/offline.yaml --to fit --allow-io
```

`--to fit` runs everything up to the posts. A run you start yourself cannot
wait for an approval, so without `--to` mdBlocks refuses it before any block
starts. `tools/test.sh` also runs the automation in a copy of the project
and checks that it stops with one decision for the three posts.

## Use your own

1. Sign in to each network, as each block's page says, and set its secret
   to the credential:

   ```sh
   mdb credentials add x --name x --client-id <id> --scope tweet.write
   mdb credentials add linkedin --name linkedin --client-id <id> --client-secret <secret> --scope w_member_social
   mdb credentials add reddit --name reddit --client-id <id> --scope submit
   ```

   Set `X_ACCESS_TOKEN` to `credential://x`, `LINKEDIN_ACCESS_TOKEN` to
   `credential://linkedin` and `REDDIT_ACCESS_TOKEN` to
   `credential://reddit`, and put your key in `ANTHROPIC_API_KEY`. Reddit
   answers only an app it has approved, and a LinkedIn sign-in lasts 60
   days, so add it again when `mdb credentials list` says it ends.
2. Register the targets as above, with destinations that name your
   accounts, such as `--destination "X: @yourname"`.
3. In `presets/weekly.yaml`, set `subreddit` and put your Reddit username
   in `user_agent`.
4. Change the day, time or time zone in
   [`automations/weekly.yaml`](automations/weekly.yaml) if Monday at 9:00
   in New York does not suit. Turn it on with
   `mdb automations enable social-posts:weekly` and keep
   `mdb automations start` running.

Each Monday's run drafts the posts and stops. `mdb approvals list` shows its
decision, and `mdb approvals show <decision>` lists the three posts it
holds by their stored objects; it does not show their text yet.
`mdb approvals answer <decision> approve` approves all three, `--only x`
(repeatable) approves some, and `reject` approves none. A
decision not answered within 7 days expires.

This version of mdBlocks records the answer but does not yet publish the
approved posts; that step, and an approval dialog in the app, are still to
come.
