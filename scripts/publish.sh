#!/bin/bash
# publish.sh "<commit message>": secret check, commit everything, push to main (trunk-based).
set -e; cd "$(dirname "$0")/.."
python3 scripts/report.py > /dev/null 2>&1 || true
scripts/check-secrets.sh
git add -A
git diff --cached --quiet && { echo "nothing to commit"; exit 0; }
git commit -q -m "$1" && git push -q origin main && echo "pushed: $1"
