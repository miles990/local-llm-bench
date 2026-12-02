# 從零重跑

全部在一台 Apple Silicon Mac 上跑。下面的路徑都用 `~`，換成你自己的就好。

> **2026-12-02 之後**：Gemma 4（官方、無審查）和 CLEANUP.md 裡 A 類的模型檔都已從 Mac mini 刪除。要重跑這些組合，先照 [CLEANUP.md](CLEANUP.md) 的指令重新下載（下面表格的來源欄也一樣）。

## 1. 裝引擎

```bash
brew install llama.cpp            # 這次是 1.1.0 build 12774
brew install splash               # Splash 1.7.4（只支援 Qwen3.6、Qwen3.8、Inkling-2、Flint 這幾個家族）
uv venv ~/opt/mlx-venv -p 3.12 && VIRTUAL_ENV=~/opt/mlx-venv uv pip install mlx-lm   # mlx-lm 0.32.2、mlx 0.32.5
npm i -g @earendil-works/pi-coding-agent                                          # Pi 1.7.0
```

PrismML 的 llama.cpp fork（Bonsai 的 PQ2_0／PTQ1_0 要用）：到
[PrismML-Eng/llama.cpp releases](https://github.com/PrismML-Eng/llama.cpp/releases) 下載 macos-arm64 版，解到 `~/opt/llama-prism/`。這次是 `prism-b12232`。

LM Studio 沒測：它底下也是 llama.cpp 和 MLX，兩個都已經直接測了。

## 2. 下載模型

每一列是 Hugging Face 的 repo 和檔名，放到 `combos.tsv` 寫的路徑。

| 組合 | repo | 檔案 |
|---|---|---|
| gemma4-it.llama | unsloth/gemma-4-26B-A4B-it-GGUF | gemma-4-26B-A4B-it-UD-IQ4_XS.gguf |
| gemma4-it.mlx | mlx-community/gemma-4-26b-a4b-it-4bit | 整個 repo |
| gemma4-unc.llama | HauhauCS/Gemma4-26B-A4B-Uncensored-HauhauCS-Balanced | Gemma4-26B-A4B-Uncensored-HauhauCS-Balanced-IQ4_XS.gguf |
| inkling.* | ggml-org/Inkling-2-Mini-GGUF | Inkling-2-Mini-IQ4_NL.gguf |
| inkling-pi.llama | harness-hub/Inkling-2-Mini-pi-adapted-GGUF | Inkling-2-Mini-pi-adapted-lora-F16.gguf |
| inkling*.splash 的草稿 | incoai/Inkling-2-Mini-DFlash2 | 整個 repo |
| inkling-unc.* | AtomicChat/Inkling-2-Mini-Uncensored-GGUF | Inkling-2-Mini-Uncensored-AD-IQ4_XS.gguf |
| qwen36.* | unsloth/Qwen3.6-35B-A3B-GGUF | Qwen3.6-35B-A3B-UD-IQ4_XS.gguf |
| qwen36-unc.* | HauhauCS/Qwen3.6-35B-A3B-Uncensored-HauhauCS-Aggressive | IQ4_XS 那個 .gguf |
| qwen36*.splash 的草稿 | incoai/Qwen3.6-35B-A3B-DFlash2 | 整個 repo |
| bonsai.prism | prism-ml/Ternary-Bonsai-2.5-27B-GGUF | Ternary-Bonsai-2.5-27B-PQ2_0.gguf |
| bonsai.llama | prism-ml/Ternary-Bonsai-2.5-27B-GGUF | Ternary-Bonsai-2.5-27B-Q2_0.gguf |
| bonsai-unc.prism | AtomicChat/Ternary-Bonsai-2.5-27B-Uncensored-GGUF | Ternary-Bonsai-2.5-27B-Uncensored-PTQ1_0.gguf |
| bonsai.mlx | prism-ml/Ternary-Bonsai-2.5-27B-mlx-2bit | 整個 repo |
| lfm25.llama | unsloth/LFM2.5-24B-A2B-GGUF | LFM2.5-24B-A2B-UD-Q4_K_XL.gguf |
| lfm25.mlx | LiquidAI/LFM2.5-24B-A2B-MLX-4bit | 整個 repo |
| lfm25-unc.llama | AtomicChat/LFM2.5-24B-A2B-Uncensored-GGUF | LFM2.5-24B-A2B-Uncensored-AD-Q4_K_M.gguf |
| 調校：MTP | HauhauCS/Gemma4-26B-A4B-QAT-Uncensored-HauhauCS-Balanced-MTP | mtp-gemma-4-26B-A4B-it.gguf |
| 調校：llama.cpp DFlash2 | maternion/Inkling-2-Mini-DFlash2-GGUF | Inkling-2-Mini-DFlash2-Draft-Q8_0.gguf |

下載可以用 `curl -L -C - -o <檔> https://huggingface.co/<repo>/resolve/main/<檔名>`。

## 3. 跑

先把其他在跑的模型關掉，記憶體要乾淨。

```bash
scripts/run-combo.sh gemma4-unc.llama     # 一個組合：開伺服器→全部題目→關掉→results/raw/<id>.json
scripts/queue.sh <id> <id> ...            # 一個接一個跑，每跑完一個就 commit＋push
scripts/tune.sh                           # 調校：只量速度和記憶體，results/raw/tuning/
scripts/coresident.sh                     # 多顆同時常駐，results/raw/coresident/
python3 scripts/report.py                 # 產生 results/summary.md、summary.json
```

伺服器都開在 `127.0.0.1:8899`，API 模型名稱一律叫 `default_model`。啟動指令在 `scripts/serve.sh`：

```bash
llama-server --host 127.0.0.1 --port 8899 -np 1 -c 32768 -ngl 99 --jinja --alias default_model -m <gguf> -fa on
~/opt/llama-prism/llama-server（同上）
splash serve --model local/bench --served-model-name default_model --model-dir <gguf> --draft-model <DFlash2 dir> \
  --port 8899 --max-context 32K --offline --no-webui --language-only --idle-release off --max-concurrent-requests 1
mlx_lm.server --port 8899 --model <mlx dir> --max-tokens 8192
```

## 4. 測什麼

每個組合跑同一套（`scripts/bench.py`、`scripts/pi.sh`），只走 OpenAI 相容的 `/v1/chat/completions`，所以每個引擎量法一樣。每項 3 次，取中位數。

| 項目 | 怎麼量 |
|---|---|
| 首字延遲 TTFT | 約 1.1k token 的提示，送出到第一個 token（思考或正文都算） |
| 讀提示速度 | 提示 token 數 ÷ TTFT。短的約 1.1k、長的約 7.5–8.4k token。每次前面加隨機字串，避免吃到快取 |
| 生成速度 | 關思考，寫長文 256 token，(token 數 − 1) ÷ 第一個到最後一個 token 的時間 |
| 記憶體 | `scripts/mem.py` 每秒取樣：系統剩餘％（`kern.memorystatus_level`，等於 `memory_pressure` 的 free percentage）、wired 增加量（Metal 的記憶體算在這）、伺服器 RSS |
| 工具呼叫 | 8 題（5 題單一呼叫、不該呼叫、平行兩個、兩步驟帶工具結果）× 3 輪＝24 |
| 寫程式 | `parse_duration()` 規格加隱藏測試，3 次 |
| Pi | Pi 1.7.0 關掉 skills／context 檔／extensions／MCP。簡單題：修 1 個檔的 2 個 bug。多檔題：跨 3 個檔修 bug 加 `--month` 參數，隱藏檢查。各 3 次，每次最多 900 秒 |
| 中文聊天 | 語音助理口吻 5 題 × 3 輪：開口時間、全部時間、有沒有簡體字／空白／漏出模板標記。文字存在 raw JSON 裡 |
| 小說 | 600 字短篇開頭 × 3：生成速度、字數、簡體字。品質人工打分，存在 `results/quality.json` |

取樣溫度：工具、程式 0.6（Bonsai 照官方 1.0）；聊天、小說 0.8。

題目全部在 `prompts/`。

## 5. 推薦組合（README 結論裡每一項都是這樣實測的）

每個組合的原始 JSON 在 `results/raw/<id>.json`。同一組指令重跑：

```bash
# 全能／聊天／小說（Qwen3.6 無審查，Splash，全專家）
scripts/run-combo.sh qwen36-unc.splash
# 同上，專家限 8G（常駐版）。伺服器參數就是 `--expert-memory 8G`
scripts/run-combo.sh qwen36-unc.splash8g
# 寫程式／Pi（Inkling 無審查，Splash）
scripts/run-combo.sh inkling-unc.splash
# 目前 main 的對照（Gemma 無審查，llama.cpp）
scripts/run-combo.sh gemma4-unc.llama
```

Splash 手動開的完整指令（`scripts/serve.sh` 做的事）：

```bash
DFLASH_DRAFT=~/.llm/models/splash/Qwen3.6-35B-A3B-DFlash2 \
PORT=8899 scripts/serve.sh splash <Qwen3.6 無審查 IQ4_XS .gguf> --expert-memory 8G
```

常駐組合（兩顆同時載入，各自單跑、同時生成、第一顆跑 Pi）：

```bash
scripts/coresident.sh S6 qwen36-unc.splash8g bonsai-unc.prism   # 推薦的常駐組合；結果 results/raw/coresident/S6.json
scripts/coresident.sh S1 gemma4-unc.llama bonsai-unc.prism
```

調校（只量速度和記憶體，名稱和參數在 `tuning.tsv`）：

```bash
scripts/tune.sh g.kv-q8 g.mtp q.ncmoe13 qs.expert8G     # 不帶參數就全跑
scripts/bandwidth.py                                    # 要用 MLX 的 python：~/opt/mlx-venv/bin/python scripts/bandwidth.py
```

只重跑某幾個題組（例如設定修正後）：`scripts/rerun-sections.sh <id> perf,zh,novel "<原因>"`。
每一步之後 `scripts/publish.sh "<訊息>"` 會跑 `scripts/check-secrets.sh`（檢查有沒有金鑰、主機名、序號）再 commit＋push。

注意：`run-combo.sh`／`tune.sh` 開始前會呼叫 `macmini-setup/bin/llm unload`（如果存在）把正式環境的模型卸下來騰記憶體，下次有請求時正式環境會自己重新載入。沒有這個工具就自己先把其他模型關掉。

## 6. 清理後驗證

照 [CLEANUP.md](CLEANUP.md) 清完以後，確認推薦組合還能跑（不需要重新下載任何東西）：

```bash
scripts/run-combo.sh qwen36-unc.splash8g 1     # 後面的數字是輪數，1 輪約 5 分鐘，看工具／程式／Pi 有沒有過
scripts/run-combo.sh inkling-unc.splash 1
scripts/coresident.sh S6 qwen36-unc.splash8g bonsai-unc.prism
python3 scripts/report.py
```

換 main 後經門牌 8800 的驗證（金鑰用環境變數 `BENCH_API_KEY`，不要寫進檔案）：

```bash
export BENCH_API_KEY=$(cat ~/.config/macmini-setup/llm.key)
NT='{"chat_template_kwargs":{"enable_thinking":false}}'
python3 scripts/bench.py --base http://127.0.0.1:8800/v1 --model main --out results/raw/cutover/gateway-main.client.json --reps 3 --think "$NT" --nothink "$NT" --only perf,tools,zh
python3 scripts/vision.py --base http://127.0.0.1:8800/v1 --out results/raw/cutover/gateway-main.vision.json --reps 1 --nothink '{"model":"main","chat_template_kwargs":{"enable_thinking":false}}'
for i in 1 2 3; do scripts/pi.sh easy results/raw/cutover/gateway-main.pi-easy.$i.json http://127.0.0.1:8800/v1 main; done
```

要重測被清掉的組合：依 CLEANUP.md 表格的「怎麼重新取得」下載，再 `scripts/run-combo.sh <id>`。結果會寫到 `results/raw/`，覆蓋同名檔前先 `git mv` 備份。

## 7. 看圖測項

```bash
<有 Pillow 的 python> scripts/make-vision-images.py     # 重畫 prompts/vision/ 的合成圖（Splash 內附的 python 就有 Pillow）
scripts/vision-run.sh vqwen-unc.splash 3                # 一個設定：載入（加 mmproj）→ 文字速度（bench.py --only perf）→ 12 題看圖 → results/raw/vision/<id>.json
```

設定列在 `vision.tsv`（對應 `combos.tsv` 的哪一列、mmproj 在哪）。llama.cpp 是加 `--mmproj <檔>`；Splash 設環境變數 `SPLASH_MMPROJ=<檔>`（`serve.sh` 就會用 `--mmproj` 取代 `--language-only`）。
標準答案和比對規則在 `prompts/vision/vision.json`。`python3 scripts/report.py` 會把結果寫進 `results/summary.md` 的「看圖」。
