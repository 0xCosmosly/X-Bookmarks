# X Bookmarks Skill

Turn your X/Twitter bookmarks from a graveyard of good intentions into actionable work.

## What It Does

- Fetches your X bookmarks via bird CLI or X API v2
- Summarizes and categorizes saved tweets
- Proposes specific actions you can take
- Supports scheduled digests via cron
- Tracks state to avoid duplicates

## Requirements

- bird CLI (`npm install -g bird-cli`) OR X API v2 credentials
- Python 3 (for X API v2 path)
- bash

## Installation

```bash
git clone https://github.com/0xCosmosly/x-bookmarks.git
cd x-bookmarks
```

## Authentication

### Option 1: bird CLI (Recommended)

1. Install bird CLI: `npm install -g bird-cli`
2. Create `.env.bird` file:
```bash
export BIRD_AUTH_TOKEN="your_auth_token"
export BIRD_CT0="your_ct0"
```
3. Get tokens from browser DevTools → Application → Cookies → x.com

### Option 2: X API v2

1. Create X Developer app at [developer.x.com](https://developer.x.com)
2. Run: `python3 scripts/x_api_auth.py --client-id "YOUR_CLIENT_ID"`
3. Authorize in browser — tokens auto-save to `~/.config/x-bookmarks/tokens.json`

## Usage

### Fetch Bookmarks

```bash
# Via bird CLI (source credentials first)
source .env.bird && bird --auth-token "$BIRD_AUTH_TOKEN" --ct0 "$BIRD_CT0" bookmarks --json

# Via X API v2
python3 scripts/fetch_bookmarks_api.py -n 20

# All bookmarks
python3 scripts/fetch_bookmarks_api.py --all
```

### As OpenClaw/Agent Skill

This skill is designed for AI agents using the OpenClaw framework. Place in `~/.agents/skills/x-bookmarks/` and the agent will:

1. Auto-detect bird CLI or X API availability
2. Fetch and categorize bookmarks
3. Propose actions per category
4. Track state in `memory/bookmark-state.json`

## Core Workflows

**Action-First Digest:** Don't just summarize — propose actions
- Tool bookmarks → "I can test this, set it up"
- Strategy bookmarks → "Here are actionable steps"
- News bookmarks → "This connects to your work"
- Content ideas → "Here's a draft in your voice"

**Scheduled Digest:** Run daily/weekly via cron

**Pattern Detection:** Cluster bookmarks by topic over time

**Bookmark Cleanup:** Flag stale bookmarks (>30 days) — "Use it or lose it"

## Output Format

```
📂 CATEGORY (count)
• Bookmark summary (@author)
→ 🤖 I CAN: [specific action the agent can take]
```

## Error Handling

| Error | Fix |
|-------|-----|
| `bird: command not found` | `npm i -g bird-cli` |
| "Missing required credentials" | Source .env.bird and pass --auth-token/--ct0 flags |
| "No X API token found" | Run `x_api_auth.py --client-id YOUR_ID` |
| Rate limit (429) | Wait and retry |

## File Structure

```
x-bookmarks/
├── SKILL.md              # Agent instructions
├── README.md             # This file
├── references/
│   └── auth-setup.md     # Detailed auth guide
└── scripts/
    ├── fetch_bookmarks.sh      # Bird CLI wrapper
    ├── fetch_bookmarks_api.py  # X API v2 implementation
    └── x_api_auth.py           # OAuth helper
```

## License

MIT
