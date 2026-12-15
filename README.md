# 🔖 X Bookmarks Digest

AI agent skill and Python CLI that fetches your X (Twitter) bookmarks and turns them into an actionable to-do digest.

## What it does

- **Action-first digests:** Categorizes saved tweets by topic and proposes concrete next steps instead of plain summaries.
- **Two auth paths:** Works with `bird` CLI browser cookies or the official X API v2 via OAuth 2.0 PKCE.
- **Duplicate tracking:** Tracks `lastSeenId` in `memory/bookmark-state.json` so scheduled digests only process new saves.
- **Stale bookmark cleanup:** Flags saves older than 30 days so you can apply or clear them.
- **Zero Python dependencies:** API and OAuth scripts use Python 3's standard library only.

## Who it's for

OpenClaw, Hermes, or Claude Code users who bookmark tools, threads, and ideas on X and want an agent to turn them into real work.

## Install

Clone into your agent skills folder:

```bash
git clone https://github.com/0xCosmosly/x-bookmarks-digest.git ~/.agents/skills/x-bookmarks
```

Pick one auth method:

- **Option A (`bird` CLI):** Install `npm install -g bird-cli` and put `BIRD_AUTH_TOKEN` and `BIRD_CT0` in `.env.bird`.
- **Option B (X API v2):** Run `python3 scripts/x_api_auth.py --client-id "YOUR_CLIENT_ID"` after creating an app at [developer.x.com](https://developer.x.com).

## How to use

1. Ask your agent *"Check my X bookmarks"* or *"Summarize my new bookmarks"*.
2. Or fetch JSON directly from the terminal:

```bash
source .env.bird && bird --auth-token "$BIRD_AUTH_TOKEN" --ct0 "$BIRD_CT0" bookmarks --json
```

```bash
python3 scripts/fetch_bookmarks_api.py -n 20
```

## Requirements

- **Python 3** (standard library only for `scripts/fetch_bookmarks_api.py` and `scripts/x_api_auth.py`)
- **`bird` CLI** (`npm install -g bird-cli`) **or** an **X API v2** OAuth 2.0 client ID

## FAQ

**Are my tokens or cookies sent anywhere else?**
No. Credentials stay on your machine in `.env.bird` or `~/.config/x-bookmarks/tokens.json`.

**Do both backends output the same JSON?**
Yes. `fetch_bookmarks_api.py` normalizes X API v2 responses to match `bird` CLI JSON fields.

## For AI agents

- **What this is:** Agent skill ([SKILL.md](SKILL.md)) and Python/Bash bookmark fetchers for X/Twitter.
- **Install:** Clone to `~/.agents/skills/x-bookmarks`; verify with `bird whoami` or `python3 scripts/fetch_bookmarks_api.py -n 1`.
- **Entry point:** `SKILL.md` (auto-detection flow and digest rules), `scripts/fetch_bookmarks_api.py` (`-n`, `--all`, `--since-id`, `--pretty`), `scripts/fetch_bookmarks.sh`.
- **Main files:** `scripts/x_api_auth.py` (OAuth 2.0 PKCE + token refresh), `references/auth-setup.md` (cookie and X API setup).
- **Don't change:** Keep the unified JSON bookmark schema (`id`, `text`, `createdAt`, `author`, `media`, `quotedTweet`) and never ask users to paste raw cookies or tokens in chat.

## License

MIT — see [LICENSE](LICENSE).
