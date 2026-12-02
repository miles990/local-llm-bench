#!/bin/bash
# run-combo.sh <combo id> [reps]   one combo from combos.tsv: free memory, start server, full suite, stop, write results/raw/<id>.json
set -u
ID=$1; REPS=${2:-3}
ROOT=$(cd "$(dirname "$0")/.." && pwd); cd "$ROOT"; OUT=results/raw/$ID; mkdir -p results/raw
ROW=$(grep -v '^#' combos.tsv | awk -F'|' -v id="$ID" '$1==id'); [ -n "$ROW" ] || { echo "no combo $ID"; exit 2; }
IFS='|' read -r _ MODEL VARIANT QUANT ENG MPATH XARGS THINK NOTHINK DRAFT <<< "$ROW"
QWEN_UNC=$(find "$HOME/.llm/models/models--HauhauCS--Qwen3.6-35B-A3B-Uncensored-HauhauCS-Aggressive" -name '*IQ4_XS*.gguf' ! -name 'mmproj*' | head -1)
MPATH=${MPATH/__QWEN_UNC__/${QWEN_UNC#$HOME/}}; M="$HOME/$MPATH"; XARGS=${XARGS//__HOME__/$HOME}; [ "$XARGS" = - ] && XARGS=""
[ "$DRAFT" != - ] && export DFLASH_DRAFT="$HOME/$DRAFT"
[ -e "$M" ] || { echo "{\"id\":\"$ID\",\"skipped\":\"model file missing: ~/$MPATH\"}" > $OUT.json; echo "SKIP missing"; exit 3; }
# free memory: unload the local router's models (macmini-setup `llm unload`, if present) so the bench model runs alone
[ -x "$HOME/Workspace/macmini-setup/bin/llm" ] && "$HOME/Workspace/macmini-setup/bin/llm" unload >/dev/null 2>&1
sleep 3
T0=$(python3 -c 'import time;print(time.time())')
scripts/serve.sh $ENG "$M" $XARGS > $OUT.server.log 2>&1 & SPID=$!
python3 scripts/mem.py $SPID $OUT.mem.json & MPID=$!
READY=0
for i in $(seq 1 1800); do
  kill -0 $SPID 2>/dev/null || break
  if curl -sf -m 600 http://127.0.0.1:8899/v1/chat/completions -H 'Content-Type: application/json' \
      -d '{"model":"default_model","messages":[{"role":"user","content":"hi"}],"max_tokens":4}' >/dev/null 2>&1; then READY=1; break; fi
  sleep 1
done
T1=$(python3 -c 'import time;print(time.time())'); LOAD=$(python3 -c "print(round($T1-$T0,1))")
if [ $READY = 0 ]; then
  kill $MPID; kill -INT $SPID 2>/dev/null; sleep 5; kill -9 $SPID 2>/dev/null
  python3 -c "import json;json.dump({'id':'$ID','skipped':'server failed to start','log_tail':open('$OUT.server.log',errors='ignore').read()[-1500:]},open('$OUT.json','w'),indent=1)"
  echo "SKIP server failed"; exit 4
fi
sleep 5; kill -USR1 $MPID   # mark0 = after load
echo "loaded in ${LOAD}s"
python3 scripts/bench.py --base http://127.0.0.1:8899/v1 --out $OUT.client.json --reps $REPS --think "$THINK" --nothink "$NOTHINK" > $OUT.client.log 2>&1
for i in $(seq 1 $REPS); do scripts/pi.sh easy $OUT.pi-easy.$i.json > /dev/null 2>&1; done
for i in $(seq 1 $REPS); do scripts/pi.sh multi $OUT.pi-multi.$i.json > /dev/null 2>&1; done
kill $MPID; sleep 1; kill -INT $SPID 2>/dev/null; for i in $(seq 1 30); do kill -0 $SPID 2>/dev/null || break; sleep 1; done; kill -9 $SPID 2>/dev/null
pkill -f "port 8899" 2>/dev/null; sleep 3
python3 scripts/merge.py "$ID" "$MODEL" "$VARIANT" "$QUANT" "$ENG" "~/$MPATH" "$XARGS" "$LOAD" "$REPS"
