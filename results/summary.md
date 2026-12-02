# 主表（自動產生：scripts/report.py）

數字都是 3 次的中位數。Pi 欄是「通過次數 · 中位秒數」。中文／小說品質是 1–5 的人工打分（單一評分者）。

| 組合 | 模型 | 版本 | 量化 | 引擎 | 載入s | 載入後剩% | 最低剩% | wired GB | TTFT s | 讀提示 1k | 讀提示 8k | 生成 tok/s | 工具 | 程式 | Pi 簡單 | Pi 多檔 | 中文首字 s | 中文壞回覆 | 小說 tok/s | 中文品質 | 小說品質 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gemma4-it.llama | Gemma 4 26B-A4B | official | UD-IQ4_XS 13.6GB | llama | 6.4 | 45 | 45 | 14.93 | 1.06 | 1034.0 | 1030.1 | 41.4 | 24/24 | 3/3 | 3/3 · 95s | 3/3 · 247s | 0.06 | 0/15 | 40.64 | 4.5 | 4 |
| gemma4-it.mlx | Gemma 4 26B-A4B | official | MLX 4bit 15.4GB | mlx | 5.4 | 88 | 28 | 20.13 | 0.69 | 1586.9 | 1446.4 | 52.64 | 24/24 | 3/3 | 3/3 · 58s | 2/3 · 122s | 0.04 | 0/15 | 51.2 | 4.5 | 4 |
| gemma4-unc.llama | Gemma 4 26B-A4B | uncensored (HauhauCS Balanced) | IQ4_XS 13.9GB | llama | 5.3 | 37 | 18 | 15.48 | 1.06 | 1036.2 | 1037.9 | 55.55 | 24/24 | 3/3 | 3/3 · 67s | 2/3 · 326s | 0.05 | 0/15 | 51.61 | 3.5 | 4 |
| inkling.llama | Inkling-2-Mini | official | IQ4_NL 17.6GB | llama | 7.6 | 24 | 10 | 22.55 | 4.45 | 274.3 | 230.1 | 28.89 | 24/24 | 3/3 | 3/3 · 25s | 3/3 · 101s | 3.6 | 0/15 | 27.63 | 4 | 4 |
| inkling.splash | Inkling-2-Mini | official | IQ4_NL 17.6GB | splash | 9.1 | 34 | 18 | 23.85 | 1.18 | 1034.0 | 990.7 | 51.61 | 24/24 | 3/3 | 3/3 · 8s | 3/3 · 49s | 2.21 | 0/15 | 35.11 | 4 | 4 |
| inkling-unc.llama | Inkling-2-Mini | uncensored (AtomicChat) | IQ4_XS 15.1GB | llama | 3.4 | 30 | 13 | 19.69 | 4.41 | 277.3 | 230.5 | 29.13 | 24/24 | 3/3 | 3/3 · 23s | 3/3 · 101s | 4.35 | 0/15 | 27.39 | 4 | 3.5 |
| inkling-unc.splash | Inkling-2-Mini | uncensored (AtomicChat) | IQ4_XS 15.1GB | splash | 18.1 | 40 | 25 | 20.91 | 1.2 | 1015.3 | 963.4 | 51.97 | 24/24 | 3/3 | 3/3 · 8s | 3/3 · 29s | 2.42 | 1/15 | 36.12 | 4 | 3.5 |
| inkling-pi.llama | Inkling-2-Mini + pi LoRA | official + LoRA | IQ4_NL 17.6GB + LoRA F16 | llama | 2.4 | 24 | 10 | 22.29 | 4.5 | 271.2 | 227.9 | 27.81 | 24/24 | 3/3 | 3/3 · 27s | 3/3 · 73s | 3.08 | 1/15 | 26.84 | 4 | 4 |
| lfm25.llama | LFM2.5-24B-A2B | official | UD-Q4_K_XL 14.9GB | llama | 6.3 | 42 | 42 | 15.78 | 0.87 | 1346.3 | 1434.2 | 76.07 | 24/24 | 1/3 | 3/3 · 21s | 2/3 · 150s | 0.04 | 0/15 | 74.53 | 3 | 2.5 |
| lfm25.mlx | LFM2.5-24B-A2B | official | MLX 4bit 13.6GB | mlx | 4.5 | 88 | 40 | 16.13 | 0.47 | 2508.0 | 2685.8 | 78.75 | 23/24 | 3/3 | 3/3 · 24s | 3/3 · 89s | 2.12 | 1/15 | 77.51 | 3 | 2.5 |
| lfm25-unc.llama | LFM2.5-24B-A2B | uncensored (AtomicChat) | Q4_K_M 15.4GB | llama | 4.2 | 41 | 41 | 16.25 | 0.88 | 1339.7 | 1432.8 | 66.89 | 24/24 | 3/3 | 3/3 · 23s | 2/3 · 165s | 0.05 | 0/15 | 66.12 | 3 | 2.5 |
| qwen36.llama | Qwen3.6-35B-A3B | official | UD-IQ4_XS 17.7GB | llama | 4.3 | 33 | 14 | 19.03 | 1.06 | 1062.8 | 1044.7 | 48.92 | 24/24 | 1/3 | 3/3 · 16s | 3/3 · 58s | 0.05 | 0/15 | 46.81 | 4.5 | 4.5 |
| qwen36.splash | Qwen3.6-35B-A3B | official | UD-IQ4_XS 17.7GB | splash | 19.2 | 24 | 15 | 23.94 | 0.49 | 2309.8 | 2343.2 | 90.5 | 24/24 | 2/3 | 3/3 · 8s | 2/3 · 22s | 0.04 | 0/15 | 50.37 | 4.5 | 4.5 |
| qwen36-unc.llama | Qwen3.6-35B-A3B | uncensored (HauhauCS Aggressive) | IQ4_XS 19.6GB | llama | 7.3 | 32 | 13 | 19.51 | 1.07 | 1053.0 | 1051.2 | 60.48 | 24/24 | 2/3 | 3/3 · 15s | 3/3 · 48s | 0.04 | 0/15 | 58.3 | 4.5 | 4 |
| qwen36-unc.splash | Qwen3.6-35B-A3B | uncensored (HauhauCS Aggressive) | IQ4_XS 19.6GB | splash | 12.0 | 31 | 14 | 24.87 | 0.55 | 2032.9 | 2003.5 | 93.37 | 24/24 | 2/3 | 3/3 · 8s | 3/3 · 29s | 0.03 | 0/15 | 61.62 | 4.5 | 4 |
| qwen36-unc.splash8g | Qwen3.6-35B-A3B | uncensored (HauhauCS Aggressive) | IQ4_XS 19.6GB | splash | 6.2 | 54 | 43 | 15.61 | 1.55 | 727.6 | 1980.9 | 75.77 | 24/24 | 2/3 | 3/3 · 19s | 3/3 · 49s | 0.06 | 0/15 | 51.88 | 4.5 | 4 |
| bonsai.llama | Ternary-Bonsai 2.5 27B | official | Q2_0 7.67GB (ternary) | llama | 5.1 | 60 | 30 | 10.01 | 4.9 | 229.8 | 219.1 | 16.11 | 24/24 | 3/3 | 3/3 · 40s | 3/3 · 211s | 0.14 | 0/15 | 15.23 | 3.5 | 3.5 |
| bonsai.mlx | Ternary-Bonsai 2.5 27B | official | MLX 2bit 8.6GB | mlx | 4.5 | 90 | 9 | 25.48 | 6.04 | 186.3 | 174.0 | 13.8 | 24/24 | 3/3 | 3/3 · 83s | 3/3 · 813s | 0.54 | 1/15 | 13.14 | 3.5 | 3.5 |
| bonsai.prism | Ternary-Bonsai 2.5 27B | official | PQ2_0 7.25GB (ternary) | prism | 10.2 | 62 | 26 | 9.97 | 4.72 | 238.3 | 228.2 | 16.73 | 24/24 | 3/3 | 3/3 · 36s | 3/3 · 223s | 0.13 | 1/15 | 16.41 | 3.5 | 3.5 |
| bonsai-unc.prism | Ternary-Bonsai 2.5 27B | uncensored (AtomicChat) | PTQ1_0 5.99GB (ternary) | prism | 4.4 | 65 | 63 | 8.39 | 5.35 | 210.4 | 207.1 | 19.94 | 24/24 | 3/3 | 3/3 · 34s | 3/3 · 132s | 0.24 | 2/15 | 20.35 | 2.5 | 2.5 |

## 各用途：最好與最快（只列原始數字，沒有分數）

- 最好：看品質原始指標（通過率、人工評分）。同分的依序比下一個指標。前三名。
- 最快：只在「品質合格」的組合裡比 tok/s 或秒數。各用途的合格條件寫在標題下。

### 聊天與語音

最好：中文品質評分高 → 壞回覆少 → 全程秒數短。最快合格條件：中文品質 ≥ 4 且壞回覆 ≤ 1/15。

**最好**

| 名次 | 組合 | 中文品質 | 壞回覆 | 首字 s | 短回覆全程 s | 生成 tok/s |
|---|---|---|---|---|---|---|
| 1 | qwen36-unc.splash | 4.5 | 0/15 | 0.03 | 0.38 | 93.37 |
| 2 | qwen36-unc.llama | 4.5 | 0/15 | 0.04 | 0.43 | 60.48 |
| 3 | qwen36.splash | 4.5 | 0/15 | 0.04 | 0.5 | 90.5 |

**最快**

| 名次 | 組合 | 中文品質 | 壞回覆 | 首字 s | 短回覆全程 s | 生成 tok/s |
|---|---|---|---|---|---|---|
| 1 | qwen36-unc.splash | 4.5 | 0/15 | 0.03 | 0.38 | 93.37 |
| 2 | qwen36-unc.llama | 4.5 | 0/15 | 0.04 | 0.43 | 60.48 |
| 3 | qwen36.splash | 4.5 | 0/15 | 0.04 | 0.5 | 90.5 |

### 寫程式與 Pi

最好：工具呼叫 → 寫程式 → Pi 簡單 → Pi 多檔通過率，再比 Pi 多檔秒數。最快合格條件：工具 ≥ 23/24，寫程式、Pi 簡單、Pi 多檔都 3/3。

**最好**

| 名次 | 組合 | 工具 | 程式 | Pi 簡單 | Pi 多檔 | 生成 tok/s |
|---|---|---|---|---|---|---|
| 1 | inkling-unc.splash | 24/24 | 3/3 | 3/3 · 8s | 3/3 · 29s | 51.97 |
| 2 | inkling.splash | 24/24 | 3/3 | 3/3 · 8s | 3/3 · 49s | 51.61 |
| 3 | inkling-pi.llama | 24/24 | 3/3 | 3/3 · 27s | 3/3 · 73s | 27.81 |

**最快**

| 名次 | 組合 | 工具 | 程式 | Pi 簡單 | Pi 多檔 | 生成 tok/s |
|---|---|---|---|---|---|---|
| 1 | inkling-unc.splash | 24/24 | 3/3 | 3/3 · 8s | 3/3 · 29s | 51.97 |
| 2 | inkling.splash | 24/24 | 3/3 | 3/3 · 8s | 3/3 · 49s | 51.61 |
| 3 | inkling-pi.llama | 24/24 | 3/3 | 3/3 · 27s | 3/3 · 73s | 27.81 |

### 小說與長文

最好：小說品質評分高 → 簡體字漏出少（中文壞回覆）→ 生成快。最快合格條件：小說品質 ≥ 4。

**最好**

| 名次 | 組合 | 小說品質 | 中文壞回覆 | 小說 tok/s | 字數 |
|---|---|---|---|---|---|
| 1 | qwen36.splash | 4.5 | 0/15 | 50.37 | 706 |
| 2 | qwen36.llama | 4.5 | 0/15 | 46.81 | 691 |
| 3 | qwen36-unc.splash | 4 | 0/15 | 61.62 | 714 |

**最快**

| 名次 | 組合 | 小說品質 | 中文壞回覆 | 小說 tok/s | 字數 |
|---|---|---|---|---|---|
| 1 | qwen36-unc.splash | 4 | 0/15 | 61.62 | 714 |
| 2 | qwen36-unc.llama | 4 | 0/15 | 58.3 | 782 |
| 3 | qwen36-unc.splash8g | 4 | 0/15 | 51.88 | 730 |

### 讀長 prompt

這項沒有獨立的品質指標。合格條件：工具 ≥ 23/24。最好＝讀 8k 提示 tok/s 最高；最快＝8k 提示首字秒數最短。

**最好**

| 名次 | 組合 | 讀 8k tok/s | 8k 首字 s | 讀 1k tok/s | 工具 |
|---|---|---|---|---|---|
| 1 | lfm25.mlx | 2685.8 | 3.01 | 2508.0 | 23/24 |
| 2 | qwen36.splash | 2343.2 | 3.29 | 2309.8 | 24/24 |
| 3 | qwen36-unc.splash | 2003.5 | 3.84 | 2032.9 | 24/24 |

**最快**

| 名次 | 組合 | 讀 8k tok/s | 8k 首字 s | 讀 1k tok/s | 工具 |
|---|---|---|---|---|---|
| 1 | lfm25.mlx | 2685.8 | 3.01 | 2508.0 | 23/24 |
| 2 | qwen36.splash | 2343.2 | 3.29 | 2309.8 | 24/24 |
| 3 | qwen36-unc.splash | 2003.5 | 3.84 | 2032.9 | 24/24 |

### 看圖

12 題（中文截圖 OCR 3、圖表判讀 3、UI 截圖描述 3、照片物件辨識 3），每題有標準答案，各跑 3 輪＝36 次。題目和答案在 `prompts/vision/vision.json`。最好＝答對數最高 → 同分比第一個 token 時間。最快合格條件：答對 ≥ 33/36（≥ 92%）；比第一個 token 時間、再比生成 tok/s。

**最好**

| 名次 | 組合 | 答對 | OCR | 圖表 | UI | 照片 | 第一個 token s | 整題 s | 生成 tok/s |
|---|---|---|---|---|---|---|---|---|---|
| 1 | vqwen-unc.splash | 36/36 | 9/9 | 9/9 | 9/9 | 9/9 | 0.38 | 0.46 | 119.27 |
| 2 | vinkling.splash | 36/36 | 9/9 | 9/9 | 9/9 | 9/9 | 0.53 | 2.45 | 58.98 |
| 3 | vinkling-unc.splash | 36/36 | 9/9 | 9/9 | 9/9 | 9/9 | 0.54 | 2.29 | 61.74 |

**最快**

| 名次 | 組合 | 答對 | OCR | 圖表 | UI | 照片 | 第一個 token s | 整題 s | 生成 tok/s |
|---|---|---|---|---|---|---|---|---|---|
| 1 | vqwen-unc.splash | 36/36 | 9/9 | 9/9 | 9/9 | 9/9 | 0.38 | 0.46 | 119.27 |
| 2 | vinkling.splash | 36/36 | 9/9 | 9/9 | 9/9 | 9/9 | 0.53 | 2.45 | 58.98 |
| 3 | vinkling-unc.splash | 36/36 | 9/9 | 9/9 | 9/9 | 9/9 | 0.54 | 2.29 | 61.74 |

看圖全部結果（含文字速度與記憶體，載了 mmproj 之後）：

| 組合 | 模型／版本／引擎 | 答對 | OCR | 圖表 | UI | 照片 | 第一個 token s | 看圖生成 tok/s | 文字 tg（原 → 載 mmproj） | 文字 pp8k（原 → 載 mmproj） | 最低剩%（文字／看圖，原） | wired GB（文字，原） |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| vgemma-unc.llama | Gemma 4 26B-A4B／uncensored (HauhauCS Balanced)／llama | 36/36 | 9/9 | 9/9 | 9/9 | 9/9 | 1.09 | 64.64 | 55.55 → 56.15 | 1037.9 → 1037.5 | 22／14（18） | 16.82／0.19（15.48） |
| vinkling-unc.llama | Inkling-2-Mini／uncensored (AtomicChat)／llama | 36/36 | 9/9 | 9/9 | 9/9 | 9/9 | 1.92 | 29.73 | 29.13 → 29.65 | 230.5 → 231.2 | 28／12（13） | 20.14／0.1（19.69） |
| vinkling-unc.splash | Inkling-2-Mini／uncensored (AtomicChat)／splash | 36/36 | 9/9 | 9/9 | 9/9 | 9/9 | 0.54 | 61.74 | 51.97 → 49.04 | 963.4 → 968.7 | 34／26（25） | 18.38／2.21（20.91） |
| vinkling.llama | Inkling-2-Mini／official／llama | 36/36 | 9/9 | 9/9 | 9/9 | 9/9 | 2.01 | 28.56 | 28.89 → 27.84 | 230.1 → 227.7 | 7／9（10） | 22.88／0.28（22.55） |
| vinkling.splash | Inkling-2-Mini／official／splash | 36/36 | 9/9 | 9/9 | 9/9 | 9/9 | 0.53 | 58.98 | 51.61 → 47.75 | 990.7 → 951.8 | 26／18（18） | 20.88／2.48（23.85） |
| vqwen-unc.llama | Qwen3.6-35B-A3B／uncensored (HauhauCS Aggressive)／llama | 36/36 | 9/9 | 9/9 | 9/9 | 9/9 | 1.27 | 69.03 | 60.48 → 58.42 | 1051.2 → 1054.6 | 17／10（13） | 20.75／0.14（19.51） |
| vqwen-unc.splash | Qwen3.6-35B-A3B／uncensored (HauhauCS Aggressive)／splash | 36/36 | 9/9 | 9/9 | 9/9 | 9/9 | 0.38 | 119.27 | 93.37 → 94.87 | 2003.5 → 2071.2 | 19／14（14） | 21.71／1.22（24.87） |
| vqwen-unc.splash8g | Qwen3.6-35B-A3B／uncensored (HauhauCS Aggressive)／splash | 36/36 | 9/9 | 9/9 | 9/9 | 9/9 | 1.54 | 60.6 | 75.77 → 75.01 | 1980.9 → 1961.4 | 43／39（43） | 13.61／1.71（15.61） |

### 常駐後備（同時載入兩顆以上）

合格條件：載入後各自能回應、第一顆 Pi 簡單全過。起不來或 Pi 沒全過的組合不列（見下表「同時常駐」）。最好＝整個測試期間最低剩餘記憶體最高；最快＝全部同時生成時第一顆的 tok/s 最高。

**最好**

| 名次 | 組合 | 內容 | 最低剩% | 載入後剩% | 單獨 tok/s | 同時生成 tok/s | Pi 簡單 |
|---|---|---|---|---|---|---|---|
| 1 | S6 | qwen36-unc.splash8g + bonsai-unc.prism | 11 | 29 | qwen36-unc.splash8g: 80.37；bonsai-unc.prism: 19.99 | qwen36-unc.splash8g: 26.41；bonsai-unc.prism: 20.08 | 3/3 |
| 2 | S1 | gemma4-unc.llama + bonsai-unc.prism | 7 | 20 | gemma4-unc.llama: 55.89；bonsai-unc.prism: 20.15 | gemma4-unc.llama: 13.37；bonsai-unc.prism: 20.35 | 3/3 |

**最快**

| 名次 | 組合 | 內容 | 最低剩% | 載入後剩% | 單獨 tok/s | 同時生成 tok/s | Pi 簡單 |
|---|---|---|---|---|---|---|---|
| 1 | S6 | qwen36-unc.splash8g + bonsai-unc.prism | 11 | 29 | qwen36-unc.splash8g: 80.37；bonsai-unc.prism: 19.99 | qwen36-unc.splash8g: 26.41；bonsai-unc.prism: 20.08 | 3/3 |
| 2 | S1 | gemma4-unc.llama + bonsai-unc.prism | 7 | 20 | gemma4-unc.llama: 55.89；bonsai-unc.prism: 20.15 | gemma4-unc.llama: 13.37；bonsai-unc.prism: 20.35 | 3/3 |

## 調校（只量速度和記憶體，3 次中位數）

| 名稱 | 內容 | 讀提示 1k | 讀提示 8k | 生成 tok/s | 最低剩% | wired GB |
|---|---|---|---|---|---|---|
| g.b2048-ub2048 | batch 2048 / ubatch 2048 | 1143.4 | 1081.9 | 54.73 | 39 | 17.05 |
| g.b4096-ub1024 | batch 4096 / ubatch 1024 | 1068.8 | 1022.4 | 53.81 | 43 | 15.47 |
| g.b512-ub128 | batch 512 / ubatch 128 | 771.2 | 697.2 | 54.53 | 45 | 15.14 |
| g.ctx128k-kvq8 | context 128k + KV q8_0 | 1017.2 | 986.9 | 54.07 | 41 | 16.38 |
| g.ctx128k | context 128k | 1042.8 | 1008.2 | 55.03 | 37 | 17.79 |
| g.ctx64k | context 64k | 1042.1 | 1011.7 | 55.06 | 42 | 16.11 |
| g.ctx8k | context 8k | 1044.7 | 1012.5 | 55.07 | 46 | 14.69 |
| g.fa-off | flash attention off | 963.4 | 969.4 | 54.18 | 40 | 16.66 |
| g.fa-on | baseline (flash-attn on, f16 KV, 32k, b2048/ub512) | 1042.7 | 1036.6 | 55.24 | 44 | 15.27 |
| g.kv-q4 | KV cache q4_0 | 1019.6 | 966.3 | 53.43 | 46 | 14.84 |
| g.kv-q8 | KV cache q8_0 | 1015.1 | 963.4 | 54.08 | 45 | 14.93 |
| g.mtp | speculative: Gemma 4 MTP head (0.25GB) | 1030.3 | 1019.1 | 58.01 | 42 | 15.77 |
| g.ncmoe10 | experts of first 10 layers stay in mmap (CPU side) | 386.9 | 396.8 | 43.02 | 55 | 11.4 |
| g.ncmoe20 | experts of first 20 layers in mmap | 254.5 | 264.9 | 36.9 | 68 | 7.31 |
| g.ngram | speculative: n-gram (no extra model) | 1030.1 | 1003.8 | 54.94 | 44 | 15.23 |
| gm.base | MLX baseline | 1582.2 | 1513.9 | 53.66 | 31 | 19.87 |
| gm.kv8 | MLX KV cache 8-bit | 1650.1 | None | 54.26 | 39 | 17.18 |
| gm.prefill4096 | MLX prefill step 4096 | 1585.6 | 1343.5 | 54.0 | 27 | 21.34 |
| i.base | Inkling llama.cpp no spec | 271.5 | 229.6 | 28.06 | 10 | 22.18 |
| i.dflash2 | speculative: DFlash2 draft in llama.cpp | 260.8 | 225.2 | 12.4 | 8 | 24.76 |
| q.cpumoe | Qwen3.6 all experts in mmap | 328.2 | 385.0 | 24.78 | 80 | 2.99 |
| q.ncmoe0 | Qwen3.6 all on GPU | 1036.5 | 1023.7 | 58.33 | 31 | 19.44 |
| q.ncmoe13 | Qwen3.6 n-cpu-moe 13 | 621.2 | 698.9 | 47.96 | 46 | 14.19 |
| q.ncmoe13 | Qwen3.6 n-cpu-moe 13 | 548.4 | 79.3 | 3.63 | 7 | 24.21 |
| q.ncmoe26 | Qwen3.6 n-cpu-moe 26 (old main setting) | 406.2 | 470.1 | 37.38 | 61 | 8.51 |
| qs.auto | Splash Qwen3.6, expert memory auto | 2036.3 | 2063.9 | 94.22 | 28 | 20.81 |
| qs.expert8G | Splash Qwen3.6, experts capped at 8G (production setting) | 726.4 | 1951.5 | 75.83 | 52 | 12.64 |

## 同時常駐

| 組合 | 內容 | 載入後剩餘 / 最低 | 只有一個在用 tok/s | 全部同時生成 tok/s | Pi 簡單（第一顆） |
|---|---|---|---|---|---|
| S1 | gemma4-unc.llama + bonsai-unc.prism | 20% / 最低 7% | gemma4-unc.llama: 55.89；bonsai-unc.prism: 20.15 | gemma4-unc.llama: 13.37；bonsai-unc.prism: 20.35 | 3/3 |
| S2 | gemma4-unc.llama + qwen36-unc.splash8g | 起不來：qwen36-unc.splash8g failed to start (port 8898) | | | |
| S2m | gemma4-unc.llama + qwen36-unc.splash8g (--max-memory 11G) | 起不來：qwen36-unc.splash8g (--max-memory 11G) failed to start (port 8898) | | | |
| S3 | lfm25.llama + qwen36-unc.splash8g | 起不來：qwen36-unc.splash8g failed to start (port 8898) | | | |
| S3m | lfm25.llama + qwen36-unc.splash8g (--max-memory 11G) | 起不來：qwen36-unc.splash8g (--max-memory 11G) failed to start (port 8898) | | | |
| S4 | gemma4-unc.llama + inkling.llama | 7% / 最低 4% | gemma4-unc.llama: None；inkling.llama: 26.27 | gemma4-unc.llama: None；inkling.llama: 25.73 | 0/3 |
| S5 | gemma4-unc.llama + bonsai-unc.prism + qwen36-unc.splash8g | 14% / 最低 2% | gemma4-unc.llama: None；bonsai-unc.prism: 18.17；qwen36-unc.splash8g: 52.54 | gemma4-unc.llama: None；bonsai-unc.prism: 18.16；qwen36-unc.splash8g: 24.76 | 0/3 |
| S6 | qwen36-unc.splash8g + bonsai-unc.prism | 29% / 最低 11% | qwen36-unc.splash8g: 80.37；bonsai-unc.prism: 19.99 | qwen36-unc.splash8g: 26.41；bonsai-unc.prism: 20.08 | 3/3 |

