<p align="center"><img src="assets/banner.png" alt="The Meow & Meow Discord server banner, drawn by art.py" width="720"></p>

# 🐾 Meow & Meow: Discord Server Builder

Everything that builds and runs the **Meow & Meow** Discord server. The full manual lives in the server itself,
in the owner-only channel **📕┃owner-handbook** (rebuilt from the live server on every run).

The banner above, the icon, 15 emojis and 5 stickers are all drawn by `art.py`. The server layout lives in one file, `layout.py`.

## What's in this folder

| File / folder | What it is |
|---|---|
| `layout.py` | **The server's blueprint.** Roles, categories, channels, every pinned guide and "How to use it" text, bot rules. Edit this to change the server. |
| `build.py` | Applies `layout.py` to Discord. Safe to re-run: it updates instead of duplicating. |
| `art.py` + `assets/` | Draws the icon, banner, 15 emojis and 5 stickers. |
| `cat-courier/` | The feed + paper-search bot that runs on GitHub (private repo `cat-courier`). Edit there, then upload. |
| `tools/` | Small helpers: check guide sizes, dry-run the courier, upload to GitHub, store the webhook secret. |
| `.state.json` | The builder's memory (channel/role ids). No secrets. |
| `.env` | The bot key, **only while the builder runs**. Empty or deleted the rest of the time. |
| `.gitignore` | Keeps secrets out if this folder ever goes on GitHub. |

## Running the builder

1. Developer Portal → Meow Butler → **Bot** → **Reset Token** → paste into `.env` after `DISCORD_TOKEN=`.
2. Run it (in this folder):
   - `.venv\Scripts\python build.py`: build / update everything
   - `.venv\Scripts\python build.py --audit`: what every bot and role can actually do
   - `.venv\Scripts\python build.py --check`: list channels and roles
3. Empty `.env` and **Reset Token** again (don't copy it).

## Rules that keep it safe

- **Never kick Meow Butler.** It owns the Cat Courier webhooks; Discord deletes them if it leaves.
- The bot key never stays on disk; webhook links live only in GitHub's encrypted secret `DISCORD_WEBHOOKS`.
- Third-party bots have no admin/moderation powers and see only their own channel.
- Never paste keys or webhook links into a chat.
