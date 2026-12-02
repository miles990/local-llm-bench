#!/bin/bash
# coresident.sh <set name> <combo id> [combo id ...]: load several combos at once (ports 8899, 8898, 8897 ...), then measure
#   1) memory with all loaded  2) each one's speed + zh chat while the others sit idle (3 reps)
#   3) all generating at the same time (3 reps)  4) Pi easy x3 on the first combo while the others stay loaded
# -> results/raw/coresident/<set name>.json
cd "$(dirname "$0")/.."; SET=$1; shift; O=results/raw/coresident/$SET; mkdir -p results/raw/coresident
QWEN_UNC=$(find "$HOME/.llm/models/models--HauhauCS--Qwen3.6-35B-A3B-Uncensored-HauhauCS-Aggressive" -name '*IQ4_XS*.gguf' ! -name 'mmproj*' | head -1)
[ -x "$HOME/Workspace/macmini-setup/bin/llm" ] && "$HOME/Workspace/macmini-setup/bin/llm" unload >/dev/null 2>&1; sleep 3
python3 scripts/mem.py $$ $O.mem.json & MPID=$!
PIDS=(); PORTS=(); IDS=("$@"); p=8899; FAIL=""
for ID in "${IDS[@]}"; do
  IFS='|' read -r _ MODEL VARIANT QUANT ENG MPATH XARGS THINK NOTHINK DRAFT <<< "$(grep -v '^#' combos.tsv | awk -F'|' -v id="$ID" '$1==id')"
  MPATH=${MPATH/__QWEN_UNC__/${QWEN_UNC#$HOME/}}; XARGS=${XARGS//__HOME__/$HOME}; [ "$XARGS" = - ] && XARGS=""
  [ "$DRAFT" != - ] && export DFLASH_DRAFT="$HOME/$DRAFT"
  PORT=$p scripts/serve.sh $ENG "$HOME/$MPATH" $XARGS > $O.$ID.server.log 2>&1 & PIDS+=($!); PORTS+=($p)
  for i in $(seq 1 900); do kill -0 ${PIDS[$((${#PIDS[@]}-1))]} 2>/dev/null || break; curl -sf -m 600 http://127.0.0.1:$p/v1/chat/completions -H 'Content-Type: application/json' \
      -d '{"model":"default_model","messages":[{"role":"user","content":"hi"}],"max_tokens":4}' >/dev/null 2>&1 && break; sleep 1; done
  if ! kill -0 ${PIDS[$((${#PIDS[@]}-1))]} 2>/dev/null; then FAIL="$ID failed to start (port $p)"; echo "$FAIL"; break; fi
  echo "$ID up on $p"; eval "NT_$p='$NOTHINK'"; eval "TK_$p='$THINK'"; p=$((p-1))
done
if [ -n "$FAIL" ]; then
  sleep 2; kill -USR1 $MPID; sleep 1; kill $MPID; for P in "${PIDS[@]}"; do kill -INT $P 2>/dev/null; done; sleep 10; for P in "${PIDS[@]}"; do kill -9 $P 2>/dev/null; done
  TAILS=$(for ID in "${IDS[@]}"; do tail -c 400 $O.$ID.server.log 2>/dev/null | tr '\n' ' '; done)
  python3 scripts/coresident-fail.py "$SET" "$FAIL" "$TAILS" "${IDS[@]}"
  exit 0
fi
sleep 5; kill -USR1 $MPID   # mark0 = all loaded
for k in "${!IDS[@]}"; do P=${PORTS[$k]}; eval NT=\$NT_$P
  python3 scripts/bench.py --base http://127.0.0.1:$P/v1 --out $O.${IDS[$k]}.solo.json --reps 3 --only perf,zh --nothink "$NT" > $O.${IDS[$k]}.solo.log 2>&1
done
kill -USR1 $MPID; BJ=()
for k in "${!IDS[@]}"; do P=${PORTS[$k]}; eval NT=\$NT_$P
  python3 scripts/bench.py --base http://127.0.0.1:$P/v1 --out $O.${IDS[$k]}.together.json --reps 3 --only perf --nothink "$NT" > $O.${IDS[$k]}.together.log 2>&1 & BJ+=($!)
done; wait "${BJ[@]}"
kill -USR1 $MPID
for i in 1 2 3; do scripts/pi.sh easy $O.pi-easy.$i.json http://127.0.0.1:${PORTS[0]}/v1 > /dev/null 2>&1; done
kill $MPID; for P in "${PIDS[@]}"; do kill -INT $P 2>/dev/null; done; sleep 10; for P in "${PIDS[@]}"; do kill -9 $P 2>/dev/null; done
for P in "${PORTS[@]}"; do pkill -f "port $P" 2>/dev/null; done; sleep 3
python3 - "$SET" "${IDS[@]}" <<'PY'
import glob, json, os, sys
s, ids = sys.argv[1], sys.argv[2:]; o = f"results/raw/coresident/{s}"; home = os.path.expanduser("~")
j = lambda p: json.load(open(p)) if os.path.exists(p) else None
d = {"set": s, "combos": ids, "mem": j(o + ".mem.json"),
     "solo_while_others_loaded": {i: j(f"{o}.{i}.solo.json") for i in ids},
     "all_generating_together": {i: (j(f"{o}.{i}.together.json") or {}).get("perf") for i in ids},
     "pi_easy_on_first": [j(p) for p in sorted(glob.glob(o + ".pi-easy.*.json"))]}
open(o + ".json", "w").write(json.dumps(d, indent=1, ensure_ascii=False).replace(home, "~"))
for p in glob.glob(o + ".*.solo.json") + glob.glob(o + ".*.together.json") + glob.glob(o + ".pi-easy.*.json") + [o + ".mem.json"]:
    os.remove(p)
m = d["mem"] or {}; print(s, "min_free", m.get("min_free_pct"), "after load", (m.get("marks") or {}).get("mark0"))
for i in ids:
    a = ((d["solo_while_others_loaded"][i] or {}).get("perf") or {}).get("median"); b = (d["all_generating_together"][i] or {}).get("median")
    print(i, "solo", a and a.get("tg_tps"), "together", b and b.get("tg_tps"))
PY
