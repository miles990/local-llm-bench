# 硬體

| 項目 | 值 |
|---|---|
| 機型 | Mac mini（Mac18,5，2026） |
| 晶片 | Apple M6：12 核 CPU（2 super、4 performance、6 efficiency）、12 核 GPU |
| 記憶體 | 32GB 統一記憶體 |
| 記憶體頻寬 | 官方 170GB/s（24GB／32GB 版；16GB 版是 153GB/s）。MLX 實測 copy 151.3GB/s（約官方值的 89%），原始數字在 [results/raw/tuning/bandwidth.json](results/raw/tuning/bandwidth.json)，腳本 `scripts/bandwidth.py` |
| GPU 可用上限 | Metal `recommendedMaxWorkingSetSize` = 26.8GB（約 25 GiB）。`iogpu.wired_limit_mb` = 0（系統預設） |
| Metal | Metal 4，GPU family `applegpu_g18g` |
| macOS | 27.2.1（26B131），Darwin 27.2.0 |
| 硬碟 | 內建 SSD 512GB（測試時剩約 130GB） |

查法（不會印出序號）：

```bash
system_profiler SPHardwareDataType SPDisplaysDataType SPSoftwareDataType \
  | grep -Ei "Model Name|Model Identifier|Chip|Cores|Memory|Metal|System Version|Kernel"
sysctl iogpu.wired_limit_mb hw.memsize
python -c "import mlx.core as mx; print(mx.device_info())"
```

## 這台機器的限制

- 32GB 裡 GPU 預設最多拿 26.8GB。模型檔＋KV cache 超過這個數，就會掉速或載不起來。
- 頻寬 170GB/s。生成速度的天花板大約是「頻寬 ÷ 每個 token 要讀的權重量」。所以 MoE（每 token 只讀 2–4B 參數）在這台機器上比同大小的 dense 模型快很多。
- 平常還開著瀏覽器、agent、語音助理，系統要留 8GB 以上。所以實際能給模型的大約 18–22GB。

## 實測補充

- 頻寬實測 151.3GB/s。Gemma 4 26B-A4B 每個 token 約讀 3.8B 活躍參數（IQ4_XS 約 2GB），理論上限約 75 tok/s；實測 llama.cpp 55、MLX 54，大約是上限的 70–75%。Qwen3.6-35B-A3B（約 1.7GB/token）用 Splash 到 94 tok/s，已經超過單純讀權重的上限，是因為 DFlash2 一次驗多個 token。
- GPU 上限 26.8GB 是 Metal 的 recommendedMaxWorkingSetSize。實測 Splash 跑 Qwen3.6 全專家 wired 約 21GB，再加別的模型就會 OOM（見 README 同時常駐）。
- `iogpu.wired_limit_mb`：目前是 0（預設）。調高要 sudo，這次**沒有動、沒有量**，只在 README 提建議。
- 不要同時開兩顆 14GB 以上的模型：32GB 扣掉系統與常駐服務，剩下不夠。
