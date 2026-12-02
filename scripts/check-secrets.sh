#!/bin/bash
# check-secrets.sh: refuse to publish if repo files contain secrets, private paths, Tailscale addresses or serials.
# Personal words (your name, host name ...) go one per line in ~/.config/local-llm-bench/private-patterns (kept out of the repo).
cd "$(dirname "$0")/.."
PAT='(/Users/|/home/[a-z]|\.ts\.net|(^|[^0-9.])100\.(6[4-9]|[7-9][0-9]|1[01][0-9]|12[0-7])\.[0-9]{1,3}\.[0-9]{1,3}|hf_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|Bearer [A-Za-z0-9._-]{16,}|Serial Number|Hardware UUID|Provisioning UDID)'
PRIV="$HOME/.config/local-llm-bench/private-patterns"
FILES=$(git ls-files -co --exclude-standard | grep -v '^scripts/check-secrets.sh$')
HITS=$(printf '%s\n' $FILES | xargs grep -nE "$PAT" 2>/dev/null | head -20)
[ -s "$PRIV" ] && HITS="$HITS$(printf '%s\n' $FILES | xargs grep -niF -f "$PRIV" 2>/dev/null | head -20)"
if [ -n "$HITS" ]; then echo "SECRET CHECK FAILED:"; echo "$HITS" | cut -c1-200; exit 1; fi
echo "secret check ok ($(printf '%s\n' $FILES | wc -l | tr -d ' ') files)"
