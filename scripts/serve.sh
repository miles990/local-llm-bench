#!/bin/bash
# serve.sh <engine> <model path> [extra args...]  -> foreground server on 127.0.0.1:${PORT:-8899}, API model name "default_model".
# Engines: llama (Homebrew llama.cpp), prism (PrismML llama.cpp fork), splash (Splash, needs DFLASH_DRAFT=dir), mlx (mlx_lm.server).
set -eu
ENG=$1; M=$2; shift 2; PORT=${PORT:-8899}; CTX=${CTX:-32768}
LLAMA_BIN=${LLAMA_BIN:-/opt/homebrew/bin/llama-server}
PRISM_BIN=${PRISM_BIN:-$HOME/opt/llama-prism/llama-server}
MLX_BIN=${MLX_BIN:-$HOME/opt/mlx-venv/bin/mlx_lm.server}
case $ENG in
  llama) exec "$LLAMA_BIN" --host 127.0.0.1 --port $PORT -np 1 -c $CTX -ngl 99 --jinja --no-webui --alias default_model -m "$M" "$@" ;;
  prism) exec "$PRISM_BIN" --host 127.0.0.1 --port $PORT -np 1 -c $CTX -ngl 99 --jinja --alias default_model -m "$M" "$@" ;;
  splash) unset SPLASH_API_KEY
          # default: text only (--language-only, how the main table was measured). SPLASH_MMPROJ=<file> turns vision on (--mmproj) instead.
          if [ -n "${SPLASH_MMPROJ:-}" ]; then VIS="--mmproj $SPLASH_MMPROJ"; else VIS="--language-only"; fi
          exec splash serve --model local/bench --served-model-name default_model --model-dir "$M" \
            --draft-model "$DFLASH_DRAFT" --host 127.0.0.1 --port $PORT --max-context $((CTX/1024))K --offline --no-webui \
            $VIS --idle-release off --max-concurrent-requests 1 "$@" ;;
  mlx) exec "$MLX_BIN" --host 127.0.0.1 --port $PORT --model "$M" --max-tokens 8192 "$@" ;;
  *) echo "unknown engine $ENG" >&2; exit 2 ;;
esac
