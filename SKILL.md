---
name: x-bookmarks
version: 1.1.0
description: >
  Fetch, summarize, and manage X/Twitter bookmarks via Xquik, bird CLI, or X API v2.
  Use when: (1) user says "check my bookmarks", "what did I bookmark", "bookmark digest",
  "summarize my bookmarks", "x bookmarks", "twitter bookmarks", (2) user wants a periodic
  digest of saved tweets, (3) user wants to categorize, search, or analyze their bookmarks,
  (4) scheduled bookmark digests via cron.
  Auth: Xquik API key, bird CLI with browser cookies, OR X API v2 with OAuth 2.0 tokens.
requires:
  env:
    - BIRD_AUTH_TOKEN: "X/Twitter auth token (from browser cookies, for bird CLI auth)"
    - BIRD_CT0: "X/Twitter CSRF token (from browser cookies, for bird CLI auth)"
    - X_API_BEARER_TOKEN: "Optional: X API v2 Bearer token (alternative to bird CLI)"
    - XQUIK_API_KEY: "Optional: Xquik API key for the Xquik backend"
  bins:
    - bird: "bird-cli (npm i -g bird-cli) - preferred backend"
  files:
    - .env.bird: "Optional: stores BIRD_AUTH_TOKEN and BIRD_CT0 for bird CLI"
    - ~/.config/x-bookmarks/tokens.json: "OAuth 2.0 tokens for X API v2 backend"
security:
  credentials: >
    This skill accesses X/Twitter bookmarks, which requires authentication.
    Three methods are supported: (1) Xquik using XQUIK_API_KEY,
    (2) bird CLI using browser cookies (BIRD_AUTH_TOKEN/BIRD_CT0
    sourced from .env.bird, passed via --auth-token/--ct0 flags), 
    or (3) X API v2 with OAuth 2.0 tokens stored locally.
    Credentials stay in local environment variables or token files and are sent
    only to the selected backend. The user must explicitly provide or authorize
    credentials.
  permissions:
    - read: "X/Twitter bookmarks (read-only access)"
    - write: "Local files only (bookmark state, token storage)"
---

# X Bookmarks v2

Turn X/Twitter bookmarks from a graveyard of good intentions into actionable work.

## Agent Onboarding Checklist

1. **Detect Backend**: Check for `XQUIK_API_KEY`, then the `bird` CLI, then X API tokens.
2. **Setup Credentials**: 
   - If `XQUIK_API_KEY` exists, use `python3 scripts/fetch_bookmarks_xquik.py -n 1`.
   - If `bird` exists, ask the user for their `BIRD_AUTH_TOKEN` and `BIRD_CT0` (instructions provided for Chrome/browser lookup). Create `.env.bird`.
   - If using X API, run `python3 scripts/x_api_auth.py --client-id <ID> --client-secret <Secret>`. Ask the user for these if not provided.
3. **Verify Connection**: Run the selected backend with `-n 1`.
4. **First Digest**: Run the "Action-First Digest" workflow immediately after setup.

## Data Source Selection

This skill supports **three backends**. Pick the first one that works:

### 1. Xquik backend
- No browser cookie extraction
- Uses Xquik account access
- Requires `XQUIK_API_KEY`
- Test: `python3 scripts/fetch_bookmarks_xquik.py -n 1`

### 2. bird CLI
- Fast, no API key needed, uses browser cookies
- Install: `npm install -g bird-cli`
- Test: `bird whoami` — if this prints a username, you're good

### 3. X API v2
- Works without bird CLI
- Requires an X Developer account + OAuth 2.0 app
- Setup: see [references/auth-setup.md](references/auth-setup.md) → "X API Setup"

### Auto-detection logic

```
1. If `XQUIK_API_KEY` exists → run `python3 scripts/fetch_bookmarks_xquik.py -n 1`
2. If Xquik works → use Xquik path
3. If not → check if `bird` command exists → try sourcing .env.bird and running `bird --auth-token "$BIRD_AUTH_TOKEN" --ct0 "$BIRD_CT0" whoami`
4. If bird works with credentials → use bird CLI path
5. If not → check for X API tokens (~/.config/x-bookmarks/tokens.json)
6. If tokens exist → use X API path (auto-refresh)
7. If neither → guide user through setup
```

## Fetching Bookmarks

### Via bird CLI

```bash
# Latest 20 bookmarks (default) — auto-loads credentials from .env.bird
source .env.bird && bird --auth-token "$BIRD_AUTH_TOKEN" --ct0 "$BIRD_CT0" bookmarks --json

# Specific count
source .env.bird && bird --auth-token "$BIRD_AUTH_TOKEN" --ct0 "$BIRD_CT0" bookmarks -n 50 --json

# All bookmarks (paginated)
source .env.bird && bird --auth-token "$BIRD_AUTH_TOKEN" --ct0 "$BIRD_CT0" bookmarks --all --json

# With thread context
source .env.bird && bird --auth-token "$BIRD_AUTH_TOKEN" --ct0 "$BIRD_CT0" bookmarks --include-parent --thread-meta --json

# With Chrome cookie auth (alternative, no env vars needed)
bird --chrome-profile "Default" bookmarks --json
```

**Note:** Bird CLI requires `--auth-token` and `--ct0` flags. The commands above auto-source from `.env.bird` and pass credentials via flags.

### Via X API v2

```bash
# First-time setup (opens browser for OAuth)
python3 scripts/x_api_auth.py --client-id "YOUR_CLIENT_ID" --client-secret "YOUR_SECRET"

# Fetch bookmarks (auto-refreshes token)
python3 scripts/fetch_bookmarks_api.py -n 20

# All bookmarks
python3 scripts/fetch_bookmarks_api.py --all

# Since a specific tweet
python3 scripts/fetch_bookmarks_api.py --since-id "1234567890"

# Pretty print
python3 scripts/fetch_bookmarks_api.py -n 50 --pretty
```

The API script outputs the **same JSON format** as bird CLI, so all downstream workflows work identically.

**Token management is automatic:** tokens are stored in `~/.config/x-bookmarks/tokens.json` and refreshed via the saved refresh_token. If refresh fails, the agent should guide the user to re-run `x_api_auth.py`.

### Environment variable override

If the user already has a Bearer token (e.g., from another tool), they can skip the OAuth dance:
```bash
X_API_BEARER_TOKEN="your_token" python3 scripts/fetch_bookmarks_api.py -n 20
```

### Via Xquik backend

```bash
# Latest 20 bookmarks
XQUIK_API_KEY="your_key" python3 scripts/fetch_bookmarks_xquik.py -n 20

# All bookmarks, paginated when the API returns cursors
XQUIK_API_KEY="your_key" python3 scripts/fetch_bookmarks_xquik.py --all

# Specific bookmark folder
XQUIK_API_KEY="your_key" python3 scripts/fetch_bookmarks_xquik.py --folder-id "folder_id"

# Use a custom Xquik-compatible base URL
XQUIK_API_KEY="your_key" XQUIK_BASE_URL="https://xquik.com" python3 scripts/fetch_bookmarks_xquik.py -n 20
```

The Xquik helper normalizes the response to the same core fields used by the bird and X API helpers.

Xquik is an independent third-party service. Not affiliated with X Corp. "Twitter" and "X" are trademarks of X Corp.

## JSON Output Format (all backends)

Each bookmark returns:
```json
{
  "id": "tweet_id",
  "text": "tweet content",
  "createdAt": "2026-02-11T01:00:06.000Z",
  "replyCount": 46,
  "retweetCount": 60,
  "likeCount": 801,
  "bookmarkCount": 12,
  "viewCount": 50000,
  "author": { "username": "handle", "name": "Display Name" },
  "media": [{ "type": "photo|video", "url": "..." }],
  "quotedTweet": { "id": "..." }
}
```

## Core Workflows

### 1. Action-First Digest (Primary Use Case)

The key differentiator: don't just summarize, **propose actions the agent can execute**.

1. Fetch bookmarks (Xquik, bird, or X API, auto-detected)
2. Parse and categorize by topic (auto-detect: crypto, AI, marketing, tools, personal, etc.)
3. For EACH category, propose specific actions:
   - **Tool/repo bookmarks** → "I can test this, set it up, or analyze the code"
   - **Strategy/advice bookmarks** → "Here are the actionable steps extracted — want me to implement any?"
   - **News/trends** → "This connects to [user's work]. Here's the angle for content"
   - **Content ideas** → "This would make a great tweet/video in your voice. Here's a draft"
   - **Questions/discussions** → "I can research this deeper and give you a summary"
4. Flag stale bookmarks (>2 weeks old) — "Use it or lose it"
5. Deliver categorized digest with actions

Format output as:
```
📂 CATEGORY (count)
• Bookmark summary (@author)
→ 🤖 I CAN: [specific action the agent can take]
```

### 2. Scheduled Digest (Cron)

Set up a recurring bookmark check. Suggest this cron config to the user:

```
Schedule: daily or weekly
Payload: "Check my X bookmarks for new saves since last check.
  Fetch bookmarks, compare against last digest, summarize only NEW ones.
  Categorize and propose actions. Deliver to me."
```

Track state by saving the most recent bookmark ID processed. Store in workspace:
`memory/bookmark-state.json` → `{ "lastSeenId": "...", "lastDigestAt": "..." }`

### 3. Content Recycling

When user asks for content ideas from bookmarks:
1. Fetch recent bookmarks
2. Identify high-engagement tweets (>500 likes) with frameworks, tips, or insights
3. Rewrite key ideas in the user's voice (if voice data available)
4. Suggest posting times based on the bookmark's original engagement

### 4. Pattern Detection

When user has enough bookmark history:
1. Fetch all bookmarks (`--all`)
2. Cluster by topic/keywords
3. Report: "You've bookmarked N tweets about [topic]. Want me to go deeper?"
4. Suggest: research reports, content series, or tools based on patterns

### 5. Bookmark Cleanup

For stale bookmarks:
1. Identify bookmarks older than a threshold (default: 30 days)
2. For each: extract the TL;DR and one actionable takeaway
3. Present: "Apply it today or clear it"
4. User can unbookmark via: `bird unbookmark <tweet-id>` (bird only)

## Error Handling

| Error | Cause | Fix |
|-------|-------|-----|
| `bird: command not found` | bird CLI not installed | Use X API path instead, or `npm i -g bird-cli` |
| `XQUIK_API_KEY is required` | Xquik backend selected without an API key | Set `XQUIK_API_KEY`, or use bird / X API |
| `Xquik request failed` | Xquik API returned an error | Check API key, account access, and `XQUIK_BASE_URL` |
| "No Twitter cookies found" | Not logged into X in browser | Log into x.com in Chrome/Firefox, or use X API |
| Missing bird credentials | `BIRD_AUTH_TOKEN` or `BIRD_CT0` is unset | Set both variables, or use browser cookie extraction |
| No X API token found | OAuth setup has not completed | Run `scripts/x_api_auth.py`, or set `X_API_BEARER_TOKEN` |
| Token refresh failed | Refresh token expired or was revoked | Run `scripts/x_api_auth.py` again |
