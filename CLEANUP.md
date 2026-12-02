# CLEANUP：Mac mini 上哪些檔可以清

**沒有刪任何東西。** 下面是建議，等 Alex 確認再動手。大小用 GB（10⁹ bytes）。

## A. 建議移除（只有測試用，沒有推薦組合用到）

| 路徑 | 大小 | 為什麼可以清 | 怎麼重新取得 |
|---|---|---|---|
| `~/models/bench-v2/Qwen3.6-35B-A3B-GGUF` | 17.73GB | Qwen3.6 官方版：跟無審查版分數在誤差內（83.0 vs 82.4/83.5），推薦組合用無審查版 | `unsloth/Qwen3.6-35B-A3B-GGUF` → `Qwen3.6-35B-A3B-UD-IQ4_XS.gguf`；重跑 `scripts/run-combo.sh qwen36.splash`／`qwen36.llama` |
| `~/models/bench-v2/gemma-4-26b-a4b-it-4bit` | 15.39GB | Gemma 官方 MLX：推薦組合不用 MLX（主表比 llama.cpp 快 27%，但多檔 Pi 錯一次、記憶體更吃） | `mlx-community/gemma-4-26b-a4b-it-4bit` 整個 repo；`scripts/run-combo.sh gemma4-it.mlx` |
| `~/models/bench-v2/LFM2.5-24B-A2B-MLX-4bit` | 13.59GB | LFM MLX：中文品質 3、小說 2.5，沒有任何推薦組合用 | `LiquidAI/LFM2.5-24B-A2B-MLX-4bit` 整個 repo；`scripts/run-combo.sh lfm25.mlx` |
| `~/models/bench-v2/LFM2.5-24B-A2B-Uncensored-GGUF` | 15.36GB | LFM 無審查：沒有推薦組合用 | `AtomicChat/LFM2.5-24B-A2B-Uncensored-GGUF` → `LFM2.5-24B-A2B-Uncensored-AD-Q4_K_M.gguf`；`scripts/run-combo.sh lfm25-unc.llama` |
| `~/models/bench-v2/Ternary-Bonsai-2.5-27B-mlx-2bit` | 8.88GB | Bonsai MLX 2bit：全場最慢（13.8 tok/s、Pi 多檔 813s） | `prism-ml/Ternary-Bonsai-2.5-27B-mlx-2bit` 整個 repo；`scripts/run-combo.sh bonsai.mlx` |
| `~/models/bench-v2/spec/Inkling-2-Mini-DFlash2-Draft-Q8_0.gguf` | 0.54GB | llama.cpp 上的 DFlash2 草稿：實測讓 Inkling 變慢 56% | `maternion/Inkling-2-Mini-DFlash2-GGUF` → `Inkling-2-Mini-DFlash2-Draft-Q8_0.gguf`；`scripts/tune.sh i.dflash2` |
| `~/models/bonsai-2.5-27b/Ternary-Bonsai-2.5-27B-PQ2_0.gguf` | 7.25GB | Bonsai 官方 PQ2_0：只用於 bonsai.prism 對照，常駐組合用無審查 PTQ1_0（更小更快） | `prism-ml/Ternary-Bonsai-2.5-27B-GGUF` → `Ternary-Bonsai-2.5-27B-PQ2_0.gguf`；`scripts/run-combo.sh bonsai.prism` |
| `~/models/candidates/LFM2.5-24B-A2B-UD-Q4_K_XL.gguf` | 14.88GB | LFM 官方 llama.cpp：沒有推薦組合用（總分 70.6） | `unsloth/LFM2.5-24B-A2B-GGUF` → `LFM2.5-24B-A2B-UD-Q4_K_XL.gguf`；`scripts/run-combo.sh lfm25.llama` |
| `~/opt/mlx-venv` | 0.48GB | MLX 執行環境：推薦組合都不用 MLX。要再測 MLX 時重裝 | `uv venv ~/opt/mlx-venv -p 3.12 && VIRTUAL_ENV=~/opt/mlx-venv uv pip install mlx-lm==0.32.2` |
| `~/agents/local-llm-bench` | 0.02GB | 舊版小測試，已被這個 repo 取代 | 不用重取（舊結果都已重測） |

**A 合計可釋放：94.13GB**（磁碟目前剩約 44GiB，清完約 132GiB）。

## B. 正式環境還在用，除非 Alex 改選，不要清

| 路徑 | 大小 | 說明 | 怎麼重新取得 |
|---|---|---|---|
| `~/models/candidates/gemma-4-26B-A4B-it-UD-IQ4_XS.gguf` | 13.60GB | Gemma 官方 llama.cpp。macmini-setup README 寫「官方 it 版檔留在 `~/models/candidates/` 當備援」，所以**預設不列入可清**，等 Alex 決定 | `unsloth/gemma-4-26B-A4B-it-GGUF` → `gemma-4-26B-A4B-it-UD-IQ4_XS.gguf` |
| `~/.llm/models/models--ggml-org--Inkling-2-Mini-GGUF` | 17.97GB | 正式環境 `inkling` 別名用的官方 IQ4_NL＋mmproj（含 `~/models/inkling-2-mini` 的連結）。如果 Alex 改用 Inkling 無審查版才可清 | `ggml-org/Inkling-2-Mini-GGUF:IQ4_NL`（macmini-setup 會自己下載） |
| `~/.llm/models/models--prism-ml--Ternary-Bonsai-2.5-27B-GGUF` | 8.30GB | 正式環境 `bonsai` 別名用的 Q2_0（資料夾含 0.63GB 的 mmproj）。如果 Alex 改用無審查 PTQ1_0 才可清 | `prism-ml/Ternary-Bonsai-2.5-27B-GGUF` → `Ternary-Bonsai-2.5-27B-Q2_0.gguf` |
| `~/.llm/models/lora/Inkling-2-Mini-pi-adapted-lora-F16.gguf` | 0.03GB | 正式 `inkling` 別名的 LoRA；實測 LoRA 沒有明顯好處（Pi 多檔快 28 秒，但中文略差） | `harness-hub/Inkling-2-Mini-pi-adapted-GGUF` |

B 合計：39.90GB（Alex 若全部改採推薦、不再用正式環境那幾顆，A＋B ＝ 134.03GB）。

## C. 保留（推薦組合會用到）

| 路徑 | 大小 | 用途 |
|---|---|---|
| `~/.llm/models/models--HauhauCS--Gemma4-26B-A4B-Uncensored-HauhauCS-Balanced` | 15.13GB | 現在的 main（Gemma 4 無審查，含看圖 mmproj）；常駐組合 S1 也用 |
| `~/.llm/models/mmproj` | （已計入） | main 的看圖投影檔（同一個檔的連結）；已算在上一列，不重複計 |
| `~/.llm/models/models--HauhauCS--Qwen3.6-35B-A3B-Uncensored-HauhauCS-Aggressive` | 19.63GB | 全能推薦：Qwen3.6 無審查 on Splash（限 8G／全專家） |
| `~/.llm/models/splash/Qwen3.6-35B-A3B-DFlash2` | 1.05GB | Qwen3.6 的 DFlash2 草稿，Splash 必要 |
| `~/models/bench-v2/Inkling-2-Mini-Uncensored-GGUF` | 15.08GB | 寫程式推薦：Inkling 無審查 on Splash |
| `~/models/bench-v2/Inkling-2-Mini-DFlash2` | 0.99GB | Inkling 的 Splash 草稿 |
| `~/models/bench-v2/Ternary-Bonsai-2.5-27B-Uncensored-GGUF` | 5.99GB | 常駐組合 S6 的輕量備援 |
| `~/models/bench-v2/spec/mtp-gemma-4-26B-A4B-it.gguf` | 0.25GB | Gemma MTP 頭（+5% 生成） |
| `~/opt/llama-prism` | 0.08GB | Bonsai 用的 PrismML llama.cpp 分支 |
| `~/.llm/models/models--ggml-org--embeddinggemma-2-GGUF` | 0.30GB | 正式環境的 embedding 模型 |

C 合計：58.50GB。

其他不動：`~/.cache/huggingface`（約 3.6GB，別的工具在用）、Homebrew 的 llama.cpp／Splash、Pi。

## 怎麼清（等 Alex 說好再跑）

```bash
# 只列 A；先看一次再刪
du -sh ~/models/bench-v2/Qwen3.6-35B-A3B-GGUF ~/models/bench-v2/gemma-4-26b-a4b-it-4bit ~/models/bench-v2/LFM2.5-24B-A2B-MLX-4bit ~/models/bench-v2/LFM2.5-24B-A2B-Uncensored-GGUF ~/models/bench-v2/Ternary-Bonsai-2.5-27B-mlx-2bit ~/models/bench-v2/spec/Inkling-2-Mini-DFlash2-Draft-Q8_0.gguf ~/models/bonsai-2.5-27b/Ternary-Bonsai-2.5-27B-PQ2_0.gguf ~/models/candidates/LFM2.5-24B-A2B-UD-Q4_K_XL.gguf ~/opt/mlx-venv ~/agents/local-llm-bench
# rm -rf <上面要刪的>   ← 這行故意註解掉
```

## 清完怎麼確認沒壞

見 [REPRODUCE.md](REPRODUCE.md) 的「清理後驗證」。要回頭重測某個被清掉的組合，照上表的取得方法下載，再 `scripts/run-combo.sh <組合id>`。
