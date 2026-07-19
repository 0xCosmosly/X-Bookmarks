#!/usr/bin/env bash
# Fetch X bookmarks via bird CLI and output JSON
# Usage: fetch_bookmarks.sh [count] [--all] [--since-id <id>] [extra bird flags...]
#
# Examples:
#   ./fetch_bookmarks.sh 20
#   ./fetch_bookmarks.sh --all --max-pages 5
#   ./fetch_bookmarks.sh 50 --chrome-profile "Default"
#
# Environment:
#   BIRD_AUTH_TOKEN, BIRD_CT0 — preferred manual-auth variable names
#   AUTH_TOKEN, CT0 — legacy manual-auth variable names
#   BOOKMARKS_STATE — path to state file for tracking last-seen ID

set -euo pipefail

COUNT="${1:-20}"
shift 2>/dev/null || true

# Build bird command
CMD=(bird bookmarks --json)

# If count is a number, add -n flag; otherwise treat as extra flag
if [[ "$COUNT" =~ ^[0-9]+$ ]]; then
  CMD+=(-n "$COUNT")
else
  CMD+=("$COUNT")
fi

# Add auth from env if available
AUTH_TOKEN_VALUE="${BIRD_AUTH_TOKEN:-${AUTH_TOKEN:-}}"
CT0_VALUE="${BIRD_CT0:-${CT0:-}}"
if [[ -n "$AUTH_TOKEN_VALUE" ]] && [[ -n "$CT0_VALUE" ]]; then
  CMD+=(--auth-token "$AUTH_TOKEN_VALUE" --ct0 "$CT0_VALUE")
fi

# Pass through any extra flags
CMD+=("$@")

# Run and output
exec "${CMD[@]}"
