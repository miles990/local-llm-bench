# CLEANUP：Mac mini 清理紀錄

**兩次刪除都是 Alex 確認後才動手。** 大小用 GB（10⁹ bytes）。

- 2026-12-02 20:2x：A 類＋Gemma 官方與無審查版。`df` 釋放 122.3GB（可用 46.6GiB → 160.6GiB）。
- 2026-12-02 20:45：剩下等決定的四項（Inkling 官方 IQ4_NL、pi LoRA、Gemma MTP、Bonsai 官方 Q2_0）全刪。`du` 加總 26.24GB，`df` 實測釋放 26.24GB（可用 160.6GiB → 185.0GiB）。根目錄 460GiB，已用 13GiB。

驗證數字在 [README](README.md#目前這台機器的正式環境2026-12-02-2030-起alex-選的) 和 [results/raw/cutover/](results/raw/cutover/)。

下面「重新取得」的 `hf download` 指令都用 `--cache-dir ~/.llm/models`，檔案會回到原來的 HF 快取結構；要重跑某個組合就接著跑 `scripts/run-combo.sh <組合id>`（見 [REPRODUCE.md](REPRODUCE.md)）。

## 已刪（A 類：只有測試用）

| 路徑 | 大小 | 為什麼刪 | 重新取得 |
|---|---|---|---|
| `~/models/bench-v2/Qwen3.6-35B-A3B-GGUF` | 17.73GB | Qwen3.6 官方版：中文與小說品質跟無審查版相同或只差 0.5 分 | `hf download unsloth/Qwen3.6-35B-A3B-GGUF Qwen3.6-35B-A3B-UD-IQ4_XS.gguf --local-dir ~/models/bench-v2/Qwen3.6-35B-A3B-GGUF`；組合 `qwen36.splash`／`qwen36.llama` |
| `~/models/bench-v2/gemma-4-26b-a4b-it-4bit` | 15.38GB | Gemma 官方 MLX：推薦組合不用 MLX | `hf download mlx-community/gemma-4-26b-a4b-it-4bit --local-dir ~/models/bench-v2/gemma-4-26b-a4b-it-4bit`；組合 `gemma4-it.mlx` |
| `~/models/bench-v2/LFM2.5-24B-A2B-MLX-4bit` | 13.58GB | LFM MLX：中文 3、小說 2.5，沒有推薦組合用 | `hf download LiquidAI/LFM2.5-24B-A2B-MLX-4bit --local-dir ~/models/bench-v2/LFM2.5-24B-A2B-MLX-4bit`；組合 `lfm25.mlx` |
| `~/models/bench-v2/LFM2.5-24B-A2B-Uncensored-GGUF` | 15.36GB | LFM 無審查：沒有推薦組合用 | `hf download AtomicChat/LFM2.5-24B-A2B-Uncensored-GGUF LFM2.5-24B-A2B-Uncensored-AD-Q4_K_M.gguf --local-dir ~/models/bench-v2/LFM2.5-24B-A2B-Uncensored-GGUF`；組合 `lfm25-unc.llama` |
| `~/models/bench-v2/Ternary-Bonsai-2.5-27B-mlx-2bit` | 8.88GB | Bonsai MLX 2bit：全場最慢（13.8 tok/s） | `hf download prism-ml/Ternary-Bonsai-2.5-27B-mlx-2bit --local-dir ~/models/bench-v2/Ternary-Bonsai-2.5-27B-mlx-2bit`；組合 `bonsai.mlx` |
| `~/models/bench-v2/spec/Inkling-2-Mini-DFlash2-Draft-Q8_0.gguf` | 0.54GB | llama.cpp 上的 DFlash2 草稿：讓 Inkling 變慢 56% | `hf download maternion/Inkling-2-Mini-DFlash2-GGUF Inkling-2-Mini-DFlash2-Draft-Q8_0.gguf --local-dir ~/models/bench-v2/spec`；調校 `i.dflash2` |
| `~/models/bonsai-2.5-27b/Ternary-Bonsai-2.5-27B-PQ2_0.gguf` | 7.25GB | Bonsai 官方 PQ2_0：只用於對照 | `hf download prism-ml/Ternary-Bonsai-2.5-27B-GGUF Ternary-Bonsai-2.5-27B-PQ2_0.gguf --local-dir ~/models/bonsai-2.5-27b`；組合 `bonsai.prism` |
| `~/models/candidates/LFM2.5-24B-A2B-UD-Q4_K_XL.gguf` | 14.88GB | LFM 官方 llama.cpp：沒有推薦組合用 | `hf download unsloth/LFM2.5-24B-A2B-GGUF LFM2.5-24B-A2B-UD-Q4_K_XL.gguf --local-dir ~/models/candidates`；組合 `lfm25.llama` |
| `~/opt/mlx-venv` | 0.43GB | MLX 執行環境 | `uv venv ~/opt/mlx-venv -p 3.12 && VIRTUAL_ENV=~/opt/mlx-venv uv pip install mlx-lm==0.32.2` |
| `~/agents/local-llm-bench` | 0.02GB | 舊版小測試，已被這個 repo 取代 | 不用重取 |

A 小計 94.05GB。

## 已刪（Alex 20:0x 追加：Gemma 全部不留退路）

| 路徑 | 大小 | 內容 | 重新取得 |
|---|---|---|---|
| `~/models/candidates/gemma-4-26B-A4B-it-UD-IQ4_XS.gguf` | 13.60GB | Gemma 4 26B-A4B **官方** it（unsloth UD-IQ4_XS） | `hf download unsloth/gemma-4-26B-A4B-it-GGUF gemma-4-26B-A4B-it-UD-IQ4_XS.gguf --local-dir ~/models/candidates`；組合 `gemma4-it.llama` |
| `~/.llm/models/models--HauhauCS--Gemma4-26B-A4B-Uncensored-HauhauCS-Balanced`（HF 快取，含下面兩個檔） | 15.11GB | Gemma 4 26B-A4B **無審查版** `Gemma4-26B-A4B-Uncensored-HauhauCS-Balanced-IQ4_XS.gguf`（約 13.9GB）＋看圖投影檔 `mmproj-Gemma4-26B-A4B-Uncensored-HauhauCS-Balanced-f16.gguf`（約 1.2GB） | `hf download HauhauCS/Gemma4-26B-A4B-Uncensored-HauhauCS-Balanced Gemma4-26B-A4B-Uncensored-HauhauCS-Balanced-IQ4_XS.gguf mmproj-Gemma4-26B-A4B-Uncensored-HauhauCS-Balanced-f16.gguf --cache-dir ~/.llm/models`；組合 `gemma4-unc.llama`（含看圖：`vision.tsv` 的 gemma 那列） |
| `~/.llm/models/mmproj/`（只有一個連到上一列 mmproj 的連結） | 0（連結） | 舊 main 的 `--mmproj` 路徑 | 重新下載後 `mkdir -p ~/.llm/models/mmproj && ln -s <快取裡的 mmproj> ~/.llm/models/mmproj/` |
| `~/models/candidates/Gemma4-…IQ4_XS.gguf`、`mmproj-Gemma4-…f16.gguf`（兩個連結）、`~/.llm/models/.locks/models--HauhauCS--Gemma4-…` | 0（連結／鎖檔） | 同上的連結與鎖 | 隨上一列重新下載即可（連結不用補） |

Gemma 小計 28.71GB。**A＋Gemma 合計 122.76GB**（`du` 加總；`df` 實測釋放 122.3GB）。

macmini-setup 也同步拿掉了 `gemma` 這個別名與 `llm-main.sh gemma`（commit `7403025`）。要把 Gemma 加回去：重新下載後在 `models.tsv` 加一列 `core|gemma|HauhauCS/Gemma4-26B-A4B-Uncensored-HauhauCS-Balanced:IQ4_XS|13.9|600|1|hf-file = …IQ4_XS.gguf; mmproj = {MODELS}/mmproj/mmproj-…f16.gguf|…`，再 `bash macmini-setup.sh --only llm`。

## 已刪（Alex 20:43：「剩下的全刪」）

驗證通過後才刪。`models.tsv` 已拿掉 `core|inkling`（llama.cpp 官方版＋LoRA）和 `core|bonsai-q2`；門牌不再把 `bonsai` 退到 llama.cpp。同資料夾的 `mmproj-Inkling-2-Mini-Q8_0.gguf`（0.35GB）**有留**，Splash 的 Inkling 看圖還在用。

| 路徑 | 大小 | 內容 | 重新取得 |
|---|---|---|---|
| `~/.llm/models/models--ggml-org--Inkling-2-Mini-GGUF` 裡的 `Inkling-2-Mini-IQ4_NL.gguf`（blob `cbdf3fa9…`，17,627,940,768 bytes） | 17.63GB | Inkling 官方 IQ4_NL。一併刪了 snapshot 連結與 `~/models/inkling-2-mini/Inkling-2-Mini-IQ4_NL.gguf` | `hf download ggml-org/Inkling-2-Mini-GGUF Inkling-2-Mini-IQ4_NL.gguf --cache-dir ~/.llm/models`。若要加回 llama.cpp 別名，在 macmini-setup 的 `models.tsv` 加回 `core\|inkling` 那列 |
| `~/.llm/models/lora/Inkling-2-Mini-pi-adapted-lora-F16.gguf` | 0.03GB | pi 調校 LoRA（只給已刪的官方 `inkling` 別名） | `hf download harness-hub/Inkling-2-Mini-pi-adapted-GGUF Inkling-2-Mini-pi-adapted-lora-F16.gguf --local-dir ~/.llm/models/lora` |
| `~/models/inkling-2-mini/Inkling-2-Mini-pi-adapted-lora-F16.gguf` | 0.03GB | 上一列的另一份複本（不同 inode），資料夾已空所以一併刪掉 | 同上，不用單獨重抓 |
| `~/models/bench-v2/spec/mtp-gemma-4-26B-A4B-it.gguf` | 0.25GB | Gemma 的 MTP 頭 | `hf download HauhauCS/Gemma4-26B-A4B-QAT-Uncensored-HauhauCS-Balanced-MTP mtp-gemma-4-26B-A4B-it.gguf --local-dir ~/models/bench-v2/spec` |
| `~/.llm/models/models--prism-ml--Ternary-Bonsai-2.5-27B-GGUF` | 8.30GB | 官方 Q2_0（7.67GB）＋官方 mmproj（0.63GB）。一併刪了 `~/models/bonsai-2.5-27b/Ternary-Bonsai-2.5-27B-Q2_0.gguf` 連結與 `.locks` | `hf download prism-ml/Ternary-Bonsai-2.5-27B-GGUF Ternary-Bonsai-2.5-27B-Q2_0.gguf --cache-dir ~/.llm/models`。門牌已不再設 `PRISM_FALLBACK` |

這批小計 **26.24GB**（`du` 加總 26,235,824,360 bytes；`df` 實測釋放 26.24GB）。連同稍早的 A＋Gemma，累計約 148.5GB。

## 保留（正式環境在用）

| 路徑 | 大小 | 用途 |
|---|---|---|
| `~/.llm/models/models--HauhauCS--Qwen3.6-35B-A3B-Uncensored-HauhauCS-Aggressive` | 19.63GB | **main**（Splash，含看圖 mmproj）、`turbo` |
| `~/.llm/models/splash/Qwen3.6-35B-A3B-DFlash2` | 1.05GB | Qwen 的 Splash 草稿模型 |
| `~/.llm/models/models--AtomicChat--Inkling-2-Mini-Uncensored-GGUF`、`~/.llm/models/splash/Inkling-2-Mini-DFlash2` | 15.08GB＋0.99GB | `llm-main.sh inkling` 時的 main（Splash） |
| `~/.llm/models/models--ggml-org--Inkling-2-Mini-GGUF` 裡的 `mmproj-Inkling-2-Mini-Q8_0.gguf` | 0.35GB | Splash 跑 Inkling 時的看圖投影檔（官方 IQ4_NL 已刪，只留這個） |
| `~/.llm/models/models--AtomicChat--Ternary-Bonsai-2.5-27B-Uncensored-GGUF` | 5.99GB | 常駐備援 `bonsai`（PrismML） |
| `~/opt/llama-prism` | 0.08GB | PrismML 的 llama.cpp 分支 |
| `~/.llm/models/models--ggml-org--embeddinggemma-2-GGUF` | 0.31GB | embedding |

`~/models/bench-v2/Inkling-2-Mini-Uncensored-GGUF`、`…/Ternary-Bonsai-2.5-27B-Uncensored-GGUF`、`…/Inkling-2-Mini-DFlash2` 是連到上面的連結（`scripts/run-combo.sh` 的舊路徑），沒有額外佔空間。其他不動：`~/.cache/huggingface`（約 3.6GB，別的工具在用）、Homebrew 的 llama.cpp／Splash、Pi。

## 清完怎麼確認沒壞

見 [REPRODUCE.md](REPRODUCE.md) 的「清理後驗證」。重測被刪組合：照上表下載，再 `scripts/run-combo.sh <組合id>`。
