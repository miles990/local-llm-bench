# 主表（自動產生：scripts/report.py）

數字都是 3 次的中位數。Pi 欄是「通過次數 · 中位秒數」。

| 組合 | 模型 | 版本 | 量化 | 引擎 | 載入s | 載入後剩% | 最低剩% | wired GB | TTFT s | 讀提示 1k | 讀提示 8k | 生成 tok/s | 工具 | 程式 | Pi 簡單 | Pi 多檔 | 中文首字 s | 中文壞回覆 | 小說 tok/s | 綜合分 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen36-unc.splash | Qwen3.6-35B-A3B | uncensored (HauhauCS Aggressive) | IQ4_XS 19.6GB | splash | 12.0 | 31 | 14 | 24.87 | 0.55 | 2032.9 | 2003.5 | 93.37 | 24/24 | 2/3 | 3/3 · 8s | 3/3 · 29s | 0.03 | 0/15 | 61.62 | 84.3 |
| qwen36-unc.llama | Qwen3.6-35B-A3B | uncensored (HauhauCS Aggressive) | IQ4_XS 19.6GB | llama | 7.3 | 32 | 13 | 19.51 | 1.07 | 1053.0 | 1051.2 | 60.48 | 24/24 | 2/3 | 3/3 · 15s | 3/3 · 48s | 0.04 | 0/15 | 58.3 | 75.4 |
| gemma4-it.llama | Gemma 4 26B-A4B | official | UD-IQ4_XS 13.6GB | llama | 6.4 | 45 | 7 | 25.37 | 1.07 | 1022.9 | 1001.8 | 40.55 | 24/24 | 3/3 | 3/3 · 95s | 3/3 · 247s | 0.09 | 0/15 | 35.32 | 73.2 |
| gemma4-unc.llama | Gemma 4 26B-A4B | uncensored (HauhauCS Balanced) | IQ4_XS 13.9GB | llama | 5.3 | 37 | 18 | 15.48 | 1.06 | 1036.2 | 1037.9 | 55.55 | 24/24 | 3/3 | 3/3 · 67s | 2/3 · 326s | 0.05 | 0/15 | 51.61 | 72.8 |
| inkling.splash | Inkling-2-Mini | official | IQ4_NL 17.6GB | splash | 9.1 | 34 | 18 | 23.85 | 1.18 | 1034.0 | 990.7 | 51.61 | 24/24 | 3/3 | 3/3 · 8s | 3/3 · 49s | 2.21 | 0/15 | 35.11 | 62.8 |
| inkling.llama | Inkling-2-Mini | official | IQ4_NL 17.6GB | llama | 7.6 | 24 | 10 | 22.55 | 4.45 | 274.3 | 230.1 | 28.89 | 24/24 | 3/3 | 3/3 · 25s | 3/3 · 101s | 3.6 | 0/15 | 27.63 | 53.5 |
| inkling-pi.llama | Inkling-2-Mini + pi LoRA | official + LoRA | IQ4_NL 17.6GB + LoRA F16 | llama | 2.4 | 24 | 10 | 22.29 | 4.5 | 271.2 | 227.9 | 27.81 | 24/24 | 3/3 | 3/3 · 27s | 3/3 · 73s | 3.08 | 1/15 | 26.84 | 53.2 |

## 分項分數（0–100）

| 組合 | chat_voice | coding_agent | novel | speed | memory | 綜合 |
|---|---|---|---|---|---|---|
| qwen36-unc.splash | 100.0 | 91.7 | 40.0 | 100.0 | 62.0 | 84.3 |
| qwen36-unc.llama | 100.0 | 83.7 | 37.8 | 59.9 | 64.0 | 75.4 |
| gemma4-it.llama | 100.0 | 82.3 | 22.9 | 46.1 | 90.0 | 73.2 |
| gemma4-unc.llama | 100.0 | 76.8 | 33.5 | 56.4 | 74.0 | 72.8 |
| inkling.splash | 50.0 | 91.8 | 22.8 | 52.9 | 68.0 | 62.8 |
| inkling.llama | 50.0 | 85.7 | 17.9 | 23.2 | 48.0 | 53.5 |
| inkling-pi.llama | 46.7 | 87.9 | 17.4 | 22.4 | 48.0 | 53.2 |
