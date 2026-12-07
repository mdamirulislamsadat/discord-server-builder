# 🐾 Cat Courier

Posts research news, papers, blog posts and videos into the **meow & meow** Discord server every hour,
and hunts for papers by keyword.

**Actions** tab → **Cat Courier** → **Run workflow** (works in the GitHub phone app too):

| Pick | Type | What happens |
|---|---|---|
| search papers | keywords | top papers from arXiv, OpenAlex and Hugging Face land in 🎯┃radar; already-posted ones are skipped |
| follow keywords | keywords | every hour, new papers and feed posts mentioning them land in 🎯┃radar |
| unfollow keywords | keywords | stop following |
| list my keywords | nothing | shows what you follow |
| check feeds now | nothing | runs the hourly delivery right away |

Separate several keywords with commas: `speculative decoding, mixture of experts`.

- **Add or remove a feed:** edit `feeds.json` (click it → ✏️ → change → **Commit changes**).
- **Webhooks** live in the `DISCORD_WEBHOOKS` secret (Settings → Secrets and variables → Actions). Never paste them into files.
- `seen.json`, `memory.json` and `interests.json` are the courier's memory. They update themselves.
