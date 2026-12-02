#!/bin/bash
# rerun-sections.sh <combo id> <sections, e.g. perf,zh,novel> "<reason>": re-measure some sections of an existing combo with the CURRENT combos.tsv
# and replace them in results/raw/<id>.json (also replaces the memory block). Used when a setting was wrong (e.g. thinking was not really off).
set -u; ID=$1; SECS=$2; WHY=$3
ROOT=$(cd "$(dirname "$0")/.." && pwd); cd "$ROOT"; O=results/raw/$ID.rerun
ROW=$(grep -v '^#' combos.tsv | awk -F'|' -v id="$ID" '$1==id'); IFS='|' read -r _ MODEL VARIANT QUANT ENG MPATH XARGS THINK NOTHINK DRAFT <<< "$ROW"
QWEN_UNC=$(find "$HOME/.llm/models/models--HauhauCS--Qwen3.6-35B-A3B-Uncensored-HauhauCS-Aggressive" -name '*IQ4_XS*.gguf' ! -name 'mmproj*' | head -1)
MPATH=${MPATH/__QWEN_UNC__/${QWEN_UNC#$HOME/}}; XARGS=${XARGS//__HOME__/$HOME}; [ "$XARGS" = - ] && XARGS=""; [ "$DRAFT" != - ] && export DFLASH_DRAFT="$HOME/$DRAFT"
[ -x "$HOME/Workspace/macmini-setup/bin/llm" ] && "$HOME/Workspace/macmini-setup/bin/llm" unload >/dev/null 2>&1; sleep 3
scripts/serve.sh $ENG "$HOME/$MPATH" $XARGS > $O.server.log 2>&1 & SPID=$!
python3 scripts/mem.py $SPID $O.mem.json & MPID=$!
for i in $(seq 1 900); do kill -0 $SPID 2>/dev/null || break; curl -sf -m 600 http://127.0.0.1:8899/v1/chat/completions -H 'Content-Type: application/json' -d '{"model":"default_model","messages":[{"role":"user","content":"hi"}],"max_tokens":4}' >/dev/null 2>&1 && break; sleep 1; done
sleep 5; kill -USR1 $MPID
python3 scripts/bench.py --base http://127.0.0.1:8899/v1 --out $O.client.json --reps 3 --only "$SECS" --think "$THINK" --nothink "$NOTHINK" > $O.client.log 2>&1
kill $MPID; sleep 1; kill -INT $SPID 2>/dev/null; for i in $(seq 30); do kill -0 $SPID 2>/dev/null || break; sleep 1; done; kill -9 $SPID 2>/dev/null; pkill -f "port 8899"; sleep 3
python3 - "$ID" "$SECS" "$WHY" <<'PY'
import json, os, sys
i, secs, why = sys.argv[1:4]; home = os.path.expanduser("~"); p = f"results/raw/{i}.json"; o = f"results/raw/{i}.rerun"
d = json.load(open(p)); n = json.load(open(o + ".client.json")); m = json.load(open(o + ".mem.json"))
for s in secs.split(","): d["client"][s] = n[s]
d["client"]["nothink_extra"] = n["nothink_extra"]; d["mem"] = m
d.setdefault("reruns", []).append({"sections": secs, "reason": why, "at": n["finished"]})
open(p, "w").write(json.dumps(d, indent=1, ensure_ascii=False).replace(home, "~"))
for x in (o + ".client.json", o + ".mem.json"): os.remove(x)
print("rerun merged", i)
PY
