#!/bin/bash
# tune.sh [name...]: speed/memory-only runs from tuning.tsv (bench.py --only perf, 3 reps) -> results/raw/tuning/<name>.json
cd "$(dirname "$0")/.."; mkdir -p results/raw/tuning
QWEN_UNC=$(find "$HOME/.llm/models/models--HauhauCS--Qwen3.6-35B-A3B-Uncensored-HauhauCS-Aggressive" -name '*IQ4_XS*.gguf' ! -name 'mmproj*' | head -1)
NAMES=("$@"); [ ${#NAMES[@]} = 0 ] && NAMES=($(grep -v '^#' tuning.tsv | cut -d'|' -f1))
for N in "${NAMES[@]}"; do
  O=results/raw/tuning/$N; [ -f $O.json ] && { echo "have $N"; continue; }
  IFS='|' read -r _ ENG MP ARGS CTX NOTHINK WHAT <<< "$(grep -v '^#' tuning.tsv | awk -F'|' -v n="$N" '$1==n')"
  MP=${MP/__QWEN_UNC__/${QWEN_UNC#$HOME/}}; ARGS=${ARGS//__HOME__/$HOME}; [ "$ARGS" = - ] && ARGS=""
  export DFLASH_DRAFT=$HOME/.llm/models/splash/Qwen3.6-35B-A3B-DFlash2
  [ -x "$HOME/Workspace/macmini-setup/bin/llm" ] && "$HOME/Workspace/macmini-setup/bin/llm" unload >/dev/null 2>&1; sleep 3
  T0=$(date +%s); CTX=$CTX scripts/serve.sh $ENG "$HOME/$MP" $ARGS > $O.server.log 2>&1 & SPID=$!
  python3 scripts/mem.py $SPID $O.mem.json & MPID=$!; OK=0
  for i in $(seq 1 900); do kill -0 $SPID 2>/dev/null || break
    curl -sf -m 600 http://127.0.0.1:8899/v1/chat/completions -H 'Content-Type: application/json' -d '{"model":"default_model","messages":[{"role":"user","content":"hi"}],"max_tokens":4}' >/dev/null 2>&1 && { OK=1; break; }; sleep 1; done
  LOAD=$(( $(date +%s) - T0 )); sleep 5; kill -USR1 $MPID
  [ $OK = 1 ] && python3 scripts/bench.py --base http://127.0.0.1:8899/v1 --out $O.client.json --reps 3 --only perf --nothink "$NOTHINK" > $O.client.log 2>&1
  kill $MPID; sleep 1; kill -INT $SPID 2>/dev/null; for i in $(seq 30); do kill -0 $SPID 2>/dev/null || break; sleep 1; done; kill -9 $SPID 2>/dev/null; pkill -f "port 8899"; sleep 3
  python3 - "$N" "$ENG" "$MP" "$ARGS" "$CTX" "$WHAT" "$LOAD" "$OK" <<'PY'
import json, os, sys
n, eng, mp, args, ctx, what, load, ok = sys.argv[1:9]; o = f"results/raw/tuning/{n}"; home = os.path.expanduser("~")
j = lambda p: json.load(open(p)) if os.path.exists(p) else None
d = {"name": n, "engine": eng, "model_path": "~/" + mp, "args": args, "ctx": int(ctx), "what": what, "load_s": int(load), "started_ok": ok == "1",
     "perf": (j(o + ".client.json") or {}).get("perf"), "mem": j(o + ".mem.json")}
if ok != "1": d["log_tail"] = open(o + ".server.log", errors="ignore").read()[-1500:]
open(o + ".json", "w").write(json.dumps(d, indent=1, ensure_ascii=False).replace(home, "~"))
for p in (o + ".client.json", o + ".mem.json"):
    if os.path.exists(p): os.remove(p)
m = (d["perf"] or {}).get("median", {}); print(n, "ok" if ok == "1" else "FAILED", m, "min_free", (d["mem"] or {}).get("min_free_pct"))
PY
done
echo TUNE_DONE
