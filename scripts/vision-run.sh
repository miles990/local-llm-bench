#!/bin/bash
# vision-run.sh <vision id> [reps]: same model/engine settings as the base combo, plus the vision projector (llama.cpp --mmproj / Splash --mmproj, no --language-only).
# Measures (1) text speed + memory with the projector loaded (bench.py --only perf), (2) the 12-question vision set (vision.py) + memory.
# -> results/raw/vision/<vision id>.json
set -u; VID=$1; REPS=${2:-3}
ROOT=$(cd "$(dirname "$0")/.." && pwd); cd "$ROOT"; mkdir -p results/raw/vision; O=results/raw/vision/$VID
IFS='|' read -r _ BASE MMP VMAX <<< "$(grep -v '^#' vision.tsv | awk -F'|' -v id="$VID" '$1==id')"; [ -n "$BASE" ] || { echo "no vision combo $VID"; exit 2; }
IFS='|' read -r _ MODEL VARIANT QUANT ENG MPATH XARGS THINK NOTHINK DRAFT <<< "$(grep -v '^#' combos.tsv | awk -F'|' -v id="$BASE" '$1==id')"
QWEN_UNC=$(find "$HOME/.llm/models/models--HauhauCS--Qwen3.6-35B-A3B-Uncensored-HauhauCS-Aggressive" -name '*IQ4_XS*.gguf' ! -name 'mmproj*' | head -1)
MPATH=${MPATH/__QWEN_UNC__/${QWEN_UNC#$HOME/}}; M="$HOME/$MPATH"; XARGS=${XARGS//__HOME__/$HOME}; [ "$XARGS" = - ] && XARGS=""
MMF=$(ls $HOME/$MMP 2>/dev/null | head -1); [ -f "$MMF" ] || { echo "{\"id\":\"$VID\",\"skipped\":\"mmproj missing: ~/$MMP\"}" > $O.json; exit 3; }
[ "$DRAFT" != - ] && export DFLASH_DRAFT="$HOME/$DRAFT"
case $ENG in splash) export SPLASH_MMPROJ="$MMF" ;; *) XARGS="$XARGS --mmproj $MMF" ;; esac
[ -x "$HOME/Workspace/macmini-setup/bin/llm" ] && "$HOME/Workspace/macmini-setup/bin/llm" unload >/dev/null 2>&1; sleep 3
T0=$(python3 -c 'import time;print(time.time())')
scripts/serve.sh $ENG "$M" $XARGS > $O.server.log 2>&1 & SPID=$!
python3 scripts/mem.py $SPID $O.mem-text.json & MPID=$!
READY=0
for i in $(seq 1 1800); do kill -0 $SPID 2>/dev/null || break
  curl -sf -m 600 http://127.0.0.1:8899/v1/chat/completions -H 'Content-Type: application/json' -d '{"model":"default_model","messages":[{"role":"user","content":"hi"}],"max_tokens":4}' >/dev/null 2>&1 && { READY=1; break; }; sleep 1; done
LOAD=$(python3 -c "import time;print(round(time.time()-$T0,1))")
if [ $READY = 0 ]; then kill $MPID; kill -INT $SPID 2>/dev/null; sleep 5; kill -9 $SPID 2>/dev/null
  python3 -c "import json;json.dump({'id':'$VID','base':'$BASE','engine':'$ENG','skipped':'server failed to start with the vision projector','log_tail':open('$O.server.log',errors='ignore').read()[-1500:]},open('$O.json','w'),indent=1)"; echo "SKIP server failed"; exit 4; fi
sleep 5; kill -USR1 $MPID; echo "loaded in ${LOAD}s"
python3 scripts/bench.py --base http://127.0.0.1:8899/v1 --out $O.text.json --reps $REPS --only perf --nothink "$NOTHINK" > $O.text.log 2>&1
kill $MPID; sleep 1
python3 scripts/mem.py $SPID $O.mem-vision.json & MPID=$!; sleep 2; kill -USR1 $MPID
python3 scripts/vision.py --base http://127.0.0.1:8899/v1 --out $O.vision.json --reps $REPS --nothink "$NOTHINK" --max-tokens $VMAX > $O.vision.log 2>&1
kill $MPID; sleep 1; kill -INT $SPID 2>/dev/null; for i in $(seq 1 30); do kill -0 $SPID 2>/dev/null || break; sleep 1; done; kill -9 $SPID 2>/dev/null
pkill -f "port 8899" 2>/dev/null; sleep 3
python3 - "$VID" "$BASE" "$MODEL" "$VARIANT" "$QUANT" "$ENG" "$MMF" "$LOAD" "$XARGS" <<'PY'
import json, os, sys
vid, base, model, variant, quant, eng, mmf, load, xargs = sys.argv[1:10]; o = f"results/raw/vision/{vid}"; home = os.path.expanduser("~")
j = lambda p: json.load(open(p)) if os.path.exists(p) else None
d = {"id": vid, "base_combo": base, "model": model, "variant": variant, "quant": quant, "engine": eng, "mmproj": "~/" + os.path.relpath(mmf, home), "mmproj_bytes": os.path.getsize(mmf),
     "load_s": float(load), "server_args": xargs, "text": (j(o + ".text.json") or {}).get("perf"), "mem_text": j(o + ".mem-text.json"),
     "vision": j(o + ".vision.json"), "mem_vision": j(o + ".mem-vision.json")}
for k in ("mem_text", "mem_vision"):
    if d[k]: d[k].pop("series", None)
open(o + ".json", "w").write(json.dumps(d, indent=1, ensure_ascii=False).replace(home, "~"))
for s in (".text.json", ".mem-text.json", ".vision.json", ".mem-vision.json"):
    if os.path.exists(o + s): os.remove(o + s)
v = d["vision"] or {}; m = (d["text"] or {}).get("median", {})
print(vid, "vision", v.get("correct"), "/", v.get("n"), "ttft", v.get("median_ttft_s"), "vtg", v.get("median_tg_tps"), "| text tg", m.get("tg_tps"), "pp8k", m.get("pp_8k_tps"))
PY
