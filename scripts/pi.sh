#!/bin/bash
# pi.sh <easy|multi> <out.json> [base_url] [model]
# Runs the Pi coding agent (@earendil-works/pi-coding-agent) on a fixture repo against the bench server, then checks the result.
set -u
TASK=$1; OUT=$(cd "$(dirname "$2")" && pwd)/$(basename "$2"); BASE=${3:-http://127.0.0.1:8899/v1}; MODEL=${4:-default_model}
ROOT=$(cd "$(dirname "$0")/.." && pwd)
W=$(mktemp -d /tmp/pibench.XXXX); cp -R "$ROOT/prompts/pi-$TASK/." "$W/"; rm -f "$W/PROMPT.txt"
AG=$(mktemp -d /tmp/piagent.XXXX)   # isolated agent dir: only a provider pointing at the bench server
cat > "$AG/models.json" <<JSON
{"providers":{"localbench":{"baseUrl":"$BASE","api":"openai-completions","apiKey":"${BENCH_API_KEY:-none}",
 "models":[{"id":"$MODEL","name":"bench","reasoning":true,"contextWindow":32768,"maxTokens":8192}]}}}
JSON
PROMPT=$(cat "$ROOT/prompts/pi-$TASK/PROMPT.txt")
T0=$(date +%s)
( cd "$W" && timeout "${PI_TIMEOUT:-900}" pi --agent-dir "$AG" --no-session --no-skills --no-context-files --no-extensions --no-mcp --no-skills --no-context-files --no-extensions --no-mcp --provider localbench --model "$MODEL" --mode json "$PROMPT" < /dev/null > "$OUT.jsonl" 2> "$OUT.err" )
RC=$?; T1=$(date +%s)
if [ "$TASK" = easy ]; then R=$(cd "$W" && python3 test_inventory.py 2>&1 | tail -1); [ "$R" = ALL_TESTS_PASSED ] && P=true || P=false
else R=$(python3 "$ROOT/scripts/checkers/pi-multi-check.py" "$W" 2>&1 | tail -1); [ "$R" = CHECK_PASSED ] && P=true || P=false; fi
TC=$(grep -c '"type":"tool_execution_end"' "$OUT.jsonl"); TURNS=$(grep -c '"type":"turn_end"' "$OUT.jsonl")
python3 - "$OUT" "$TASK" "$RC" "$((T1-T0))" "$P" "$TC" "$TURNS" "$R" <<'PY'
import json,sys
o,t,rc,w,p,tc,tu,r=sys.argv[1:9]
json.dump({"task":t,"rc":int(rc),"wall_s":int(w),"passed":p=="true","tool_calls":int(tc),"turns":int(tu),"check_last_line":r[:200]},open(o,"w"))
PY
cat "$OUT"; echo
rm -rf "$W" "$AG"; rm -f "$OUT.jsonl"   # transcripts can be large; keep only stderr + summary
