#!/bin/bash
# queue.sh <combo ids...>: run combos one by one; a combo whose model is still downloading (bench-v2 dir without an OK line in DL_LOG) is deferred.
# After each combo: report + secret check + commit + push (trunk-based).
cd "$(dirname "$0")/.."; DL_LOG=${DL_LOG:-$HOME/agents/llm-bench-v2/dl.log}
ready(){ local p; p=$(grep -v '^#' combos.tsv | awk -F'|' -v id="$1" '$1==id{print $6}')
  case $p in models/bench-v2/*) local d=${p#models/bench-v2/}; d=${d%%/*}; grep -q "^OK [^ ]*/$d " "$DL_LOG" ;; *) return 0 ;; esac; }
Q=("$@")
while [ ${#Q[@]} -gt 0 ]; do
  NEXT=(); RAN=0
  for id in "${Q[@]}"; do
    if [ -f results/raw/$id.json ] && ! grep -q '"skipped"' results/raw/$id.json; then echo "$(date +%T) have $id"; continue; fi
    if ready $id; then echo "$(date +%T) RUN $id"; scripts/run-combo.sh $id ${REPS:-3}; echo "$(date +%T) END $id"; RAN=1
      scripts/publish.sh "results: $id" || echo "publish failed for $id"
    else NEXT+=($id); fi
  done
  Q=("${NEXT[@]}"); [ ${#Q[@]} -gt 0 ] && [ $RAN = 0 ] && { if grep -q ALLDONE "$DL_LOG"; then echo "never ready: ${Q[*]}"; break; fi; sleep 60; }
done
echo "QUEUE_DONE $(date +%T)"
