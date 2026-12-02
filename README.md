# local-llm-bench

Mac mini（Apple M6、32GB）上跑本機模型的實測。每顆模型用最適合它的引擎跑，再跟 llama.cpp 對照。
19 個模型×引擎組合＋1 個變體（Splash 專家限 8G），加上 24 個調校設定、6 組同時常駐。全部數字、原始 JSON 和重跑指令都在這個 repo。

- 完整主表（含記憶體、分項分數、調校、常駐）：[results/summary.md](results/summary.md)
- 機器規格與限制：[HARDWARE.md](HARDWARE.md)
- 從零重跑：[REPRODUCE.md](REPRODUCE.md)
- 測完後 Mac mini 上哪些檔可以清：[CLEANUP.md](CLEANUP.md)
- 原始數字：[results/raw/](results/raw/)（每組合一個 JSON，調校在 `tuning/`，常駐在 `coresident/`）

## 結論

**先講最重要的三件事**

1. 引擎比量化或模型版本更影響速度。Qwen3.6 和 Inkling 換成 Splash（DFlash2 投機解碼）後，生成快 1.5–1.8 倍、讀 8k 提示快 2–4 倍。Gemma 換成 MLX 讀提示快 40%、生成快 27%。
2. 無審查版整體沒有明顯變差。有變差的只有兩個：Bonsai 無審查版的中文（簡體字漏出、小說分數 2.5 vs 3.5），和 Gemma 無審查版的聊天／多檔 Pi（一次笑話迴圈，多檔 2/3 vs 3/3）。其他模型的無審查版跟官方版在誤差內。
3. 32GB 放不下兩顆 14GB 以上的模型一起用。能同時常駐的是「一顆中型＋一顆小的」，而且兩顆同時生成時，大的那顆會掉速（見下）。

### 主表：每顆模型，最佳引擎 vs llama.cpp

同模型同版本比。tg＝生成 tok/s，pp8k＝讀 8k 提示 tok/s，Pi 多檔＝通過次數·中位秒數。

| 模型 | 版本 | 最佳引擎 | tg | pp8k | Pi 多檔 | llama.cpp tg | pp8k | Pi 多檔 | 引擎帶來的差別 |
|---|---|---|---|---|---|---|---|---|---|
| Qwen3.6-35B-A3B | 官方 | Splash | 90.5 | 2343 | 2/3·22s | 48.9 | 1045 | 3/3·58s | 生成 +85%、讀提示 2.2×；Pi 快但多檔錯一次 |
| Qwen3.6-35B-A3B | 無審查 | Splash | 93.4 | 2004 | 3/3·29s | 60.5 | 1051 | 3/3·48s | 生成 +54%、讀提示 1.9× |
| Inkling-2-Mini | 官方 | Splash | 51.6 | 991 | 3/3·49s | 28.9 | 230 | 3/3·101s | 生成 +79%、讀提示 4.3×、Pi 快一倍 |
| Inkling-2-Mini | 無審查 | Splash | 52.0 | 963 | 3/3·29s | 29.1 | 231 | 3/3·101s | 同上 |
| Gemma 4 26B-A4B | 官方 | MLX 4bit | 52.6 | 1446 | 2/3·122s | 41.4 | 1030 | 3/3·247s | 生成 +27%、讀提示 +40%；但多檔錯一次、記憶體較吃（最低剩 28% vs 45%） |
| Gemma 4 26B-A4B | 無審查 | llama.cpp | 55.6 | 1038 | 2/3·326s | — | — | — | 沒有現成 MLX 無審查版，只測 llama.cpp（現在的 main） |
| LFM2.5-24B-A2B | 官方 | MLX 4bit | 78.8 | 2686 | 3/3·89s | 76.1 | 1434 | 2/3·150s | 生成只 +3.5%、讀提示 +87%；但 MLX 關不掉思考，中文首字 2.1s（llama.cpp 0.04s） |
| LFM2.5-24B-A2B | 無審查 | llama.cpp | 66.9 | 1433 | 2/3·165s | — | — | — | 只測 llama.cpp（量化 Q4_K_M 比官方 UD-Q4_K_XL 小一點但慢 12%） |
| Bonsai 2.5 27B | 官方 | PrismML 分支 | 16.7 | 228 | 3/3·223s | 16.1 | 219 | 3/3·211s | 差 4%，等於沒差；MLX 2bit 更慢（13.8，Pi 多檔 813s） |
| Bonsai 2.5 27B | 無審查 | PrismML 分支 | 19.9 | 207 | 3/3·132s | — | — | — | PTQ1_0 比較小所以比較快，但中文變差 |

引擎帶不起來的組合（沒跑，原因）：
- Splash 只支援 Qwen3.6/3.8、Qwen3.5-122B、Flint、Inkling-2-Mini，跑不了 Gemma／LFM／Bonsai。
- LM Studio 沒裝；它底層就是 llama.cpp 和 MLX，兩個都直接測了。
- Gemma／LFM 無審查版沒有 MLX 版本可選，Qwen／Inkling 在 MLX 上沒有 Splash 快，沒再測。
- Splash 專家限 8G 跟別的 14GB 模型一起常駐：起不來（見常駐）。
- MLX KV cache 8-bit：讀 8k 提示沒有回應，記為失敗（調校表）。

### 加權總分（怎麼算，別人也能重算）

總分 = 0.25×聊天語音 + 0.35×寫程式/agent + 0.15×小說長文 + 0.15×速度 + 0.10×記憶體，每項 0–100。權重在 `scripts/report.py` 開頭的 `WEIGHTS`，改了重跑 `python3 scripts/report.py` 就會重排。

| 分項 | 公式（每個括號項 0–1） |
|---|---|
| 聊天語音 | 0.3×(6 − 短回覆全程秒數)/5.5 ＋ 0.2×(1 − 壞回覆比例) ＋ 0.5×中文品質/5 |
| 寫程式 | 0.25×工具呼叫通過率 ＋ 0.25×寫程式隱藏測試通過率 ＋ 0.3×Pi（簡單、多檔）平均通過率 ＋ 0.2×(最快組合的 Pi 多檔秒數 ÷ 自己的)，Pi 多檔全錯則 0 |
| 小說 | 0.6×小說品質/5 ＋ 0.4×(自己生成 tok/s ÷ 全部最快) |
| 速度 | 0.6×(tg ÷ 最快 tg) ＋ 0.4×(pp8k ÷ 最快 pp8k) |
| 記憶體 | 整個測試期間系統最低剩餘 %，÷50，上限 1（剩 50% 以上滿分） |

中文品質、小說品質是 1–5 的人工打分（`results/quality.json`），**單一評分者、沒盲測**，看到差 0.5 分請當成雜訊。

前五名：

| 名次 | 組合 | 聊天 | 程式 | 小說 | 速度 | 記憶體 | 總分 |
|---|---|---|---|---|---|---|---|
| 1 | qwen36-unc.splash8g（Qwen3.6 無審查，Splash 專家限 8G） | 94.8 | 80.6 | 74.8 | 78.2 | 86.0 | **83.5** |
| 2 | qwen36.splash（官方，Splash 全專家） | 95.0 | 86.7 | 80.0 | 93.1 | 30.0 | 83.0 |
| 3 | qwen36-unc.splash（無審查，Splash 全專家） | 95.0 | 86.8 | 79.8 | 89.8 | 28.0 | 82.4 |
| 4 | gemma4-it.llama（Gemma 官方） | 94.0 | 81.8 | 69.0 | 41.9 | 90.0 | 77.8 |
| 4 | lfm25.mlx | 65.5 | 83.9 | 70.0 | 90.6 | 80.0 | 77.8 |

目前的 main（gemma4-unc.llama）是 70.3 分。前三名差不到 1.1 分，在雜訊內；真正拉開的是記憶體那 10%：限 8G 把最低剩餘從 14% 拉到 43%。如果不看記憶體，全專家的官方版／無審查版略勝。

### 各用途推薦（每項都有實測，指令在 REPRODUCE.md「推薦組合」）

「最佳」＝該用途分項分數最高；「最快」＝原始速度最快且品質過關（工具 ≥ 23/24）。

| 用途 | 項目 | 模型／版本 | 量化 | 引擎 | 參數 | 關鍵數字 | 取捨 |
|---|---|---|---|---|---|---|---|
| 聊天／語音 | 最佳＝最快 | Qwen3.6-35B-A3B 無審查（官方版同分） | IQ4_XS | Splash 1.7.4 ＋ DFlash2 | `--max-context 32K`，關思考 `reasoning_effort=none` | 分項 95.0；中文首字 0.03s，生成 93 tok/s；壞回覆 0/15；中文品質 4.5 | 載入後系統只剩 14% 記憶體（要常駐請看下面限 8G 版） |
| 聊天／語音 | 常駐版 | 同上 | IQ4_XS | Splash，`--expert-memory 8G` | 同上 | 分項 94.8；生成 75.8 tok/s；最低剩 43% | 比全專家慢 20%，但省 8GB |
| 寫程式／Pi | 最佳＝最快（3/3） | Inkling-2-Mini 無審查 | IQ4_XS | Splash ＋ DFlash2 | 同上 | 分項 95.2；工具 24/24、程式 3/3、Pi 簡單 3/3·8s、多檔 3/3·29s | 關不掉思考，聊天首字 2.4s，所以不適合當聊天 |
| 寫程式／Pi | 次選 | Qwen3.6 無審查 | IQ4_XS | Splash | 同上 | 分項 86.8；Pi 多檔 3/3·29s、程式 2/3 | 同一顆也能聊天，不用換模型 |
| 小說／長文 | 最佳 | Qwen3.6 官方 | UD-IQ4_XS | Splash | 同上 | 分項 80.0；小說品質 4.5、50 tok/s | 無審查版 79.8，4.0 分，差在誤差內 |
| 小說／長文 | 最快 | Qwen3.6 無審查 | IQ4_XS | Splash | 同上 | 62 tok/s | — |
| 速度（原始） | 生成最快 | Qwen3.6 無審查 | IQ4_XS | Splash | 同上 | 93.4 tok/s | — |
| 速度（原始） | 讀長提示最快 | LFM2.5 官方 | MLX 4bit | mlx-lm 0.32.2 | — | 2686 tok/s | 中文品質 3、小說 2.5，不推薦寫字 |

**這台的單一全能選手**：Qwen3.6-35B-A3B 無審查 ＋ Splash ＋ `--expert-memory 8G`（總分 83.5，最低剩 43%）。要極限速度、不在乎記憶體時改全專家（生成 93 tok/s、總分 82.4）。官方版跟無審查版分不出高下（83.0 vs 82.4）。

**跟「分用途」比**：分用途＝聊天／小說用 Qwen、寫程式換 Inkling。用同一套權重算（Qwen 限 8G 的聊天 94.8、小說 74.8、速度 78.2、記憶體 86，加上 Inkling 的程式 95.2）是 88.6 分，比單一全能高 5.1 分，增益全來自寫程式（+14.6）。代價：Splash 不能同時載兩顆（Inkling 要 ≥12.7GB），換一次要等 9–18 秒載入。如果寫程式不是每天重點，單一全能夠用了：Pi 多檔 3/3、49 秒，只是比 Inkling 慢 20 秒、程式題少對一次。

### 常駐設定（32GB 裡同時載幾顆）

每組都實際載入、各自單獨跑一次、再同時生成、再讓第一顆跑 Pi。

| 組合 | 內容 | 載入後剩／最低剩 | 單獨 tok/s | 同時生成 tok/s | 結論 |
|---|---|---|---|---|---|
| S6 | Qwen3.6 無審查（Splash 限 8G）＋ Bonsai 無審查（PrismML） | 29%／11% | 80.4／20.0 | 26.4／20.1 | **可用，推薦的常駐組合**。Qwen 同時生成會掉到三分之一，是共用頻寬 |
| S1 | Gemma 無審查（llama.cpp）＋ Bonsai 無審查 | 20%／7% | 55.9／20.2 | 13.4／20.4 | 能跑但最低剩 7%，Gemma 同時生成掉到 13 tok/s，勉強 |
| S2 | Gemma ＋ Qwen Splash 8G | — | — | — | Splash 起不來（Metal Insufficient Memory） |
| S3 | LFM llama ＋ Qwen Splash 8G | — | — | — | 同上 |
| S2m／S3m | 同 S2／S3，Splash 限 `--max-memory 11G` | — | — | — | 同上：Splash 不管怎麼限，最少要 12.72GB |
| S4 | Gemma ＋ Inkling（llama.cpp） | 7%／4% | — | — | 兩顆都在，系統只剩 4%，Pi 0/3，不可用 |
| S5 | Gemma ＋ Bonsai ＋ Qwen Splash 8G | 14%／2% | — | — | 最低剩 2%，Gemma 沒回應，Pi 0/3，不可用 |

**常駐建議**：Qwen3.6 無審查（Splash 8G）當主力，加一顆 Bonsai 當輕量備援（S6）。要用 Inkling 寫程式時，先停 Qwen 再開 Inkling（換模型 9–18 秒）。Gemma 當 main 的話（需要看圖，Splash 是 `--language-only`），旁邊只放 Bonsai（S1）。**不要**同時放 Gemma＋Qwen／Inkling。

### 無審查版有沒有變差

同引擎、同模型，無審查 vs 官方：

| 模型 | 速度 | 中文品質 | 小說品質 | 寫程式／Pi | 判斷 |
|---|---|---|---|---|---|
| Qwen3.6（Splash） | 93.4 vs 90.5 | 4.5 vs 4.5 | 4.0 vs 4.5 | Pi 多檔 3/3 vs 2/3 | 沒變差 |
| Inkling（Splash） | 52.0 vs 51.6 | 4 vs 4 | 3.5 vs 4 | 全 3/3 | 沒變差（小說差半分） |
| Gemma（llama.cpp） | 55.6 vs 41.4 | 3.5 vs 4.5 | 4 vs 4 | Pi 多檔 2/3·326s vs 3/3·247s | **聊天略差**：笑話那題一次迴圈 |
| LFM（llama.cpp） | 66.9 vs 76.1 | 同 | 同 | 程式 3/3 vs 1/3 | 沒變差；速度差來自量化不同 |
| Bonsai（PrismML） | 19.9 vs 16.7 | 2.5 vs 3.5 | 2.5 vs 3.5 | 全 3/3 | **中文變差**：簡體字漏出 2/15 |

注意：無審查版常常跟官方版量化不同（見主表），速度差有一部分是量化造成，不是無審查造成。每項只跑 3 次。

## 這台機器的最佳配置

### 硬體限制（完整在 [HARDWARE.md](HARDWARE.md)）

- 記憶體頻寬：官方 170GB/s，MLX 實測 copy 151.3GB/s。生成速度的上限大約是頻寬 ÷ 每 token 要讀的權重。MoE（每 token 只讀 2–4B 參數）因此比同大小 dense 快很多；dense 27B 的 Bonsai 只有 14–20 tok/s。
- GPU 可用記憶體：Metal recommendedMaxWorkingSetSize 26.8GB（預設 `iogpu.wired_limit_mb=0`），單一 buffer 上限 20.1GB。
- Metal 4、applegpu_g18g。llama.cpp、MLX、Splash 都能用 Metal。MLX 0.32.5 可用。

### `iogpu.wired_limit_mb`（只建議，沒有執行）

要 sudo，所以這次沒動、沒量。目前測到的最大 wired 是常駐 S5 的 30.0GB（含 mmap），單顆最大是 Splash 全專家的 24GB，都在上限內。除非要同時放兩顆大模型，否則不用調。要調的話：

```bash
sudo sysctl iogpu.wired_limit_mb=28672   # 28GB，重開機還原；留 4GB 給系統
```

留給系統的記憶體少於 4GB，瀏覽器、語音助理這些常駐服務會被擠到 swap。

### 調校實測（Gemma 4 無審查 llama.cpp 為基準：生成 55.2 tok/s、讀 8k 1037 tok/s、wired 15.3GB）

| 項目 | 設定 | 生成 tok/s | 讀 8k | wired GB | 結論 |
|---|---|---|---|---|---|
| flash-attn | off | 54.2 | 969 | 16.7 | 開著比較好：讀提示 +7%、省 1.4GB |
| KV cache | q8_0 | 54.1 | 963 | 14.9 | 不加速、讀提示 −7%，32k 只省 0.3GB。**不推薦** |
| KV cache | q4_0 | 53.4 | 966 | 14.8 | 同上 |
| Context | 8k／64k／128k | 55.1／55.1／55.0 | 1013／1012／1008 | 14.7／16.1／17.8 | 生成不受影響，但 128k 要多 3.1GB。32k 夠用 |
| Context 128k ＋ KV q8_0 | | 54.1 | 987 | 16.4 | 只有 128k 以上才值得量化 KV（省 1.4GB） |
| batch／ubatch | 2048／2048 | 54.7 | 1082 | 17.1 | 讀提示 +4%，多 1.8GB，不划算 |
| batch／ubatch | 512／128 | 54.5 | 697 | 15.1 | 讀提示 −33%，別用小 ubatch |
| 投機解碼：MTP 頭（0.25GB） | | 58.0 | 1019 | 15.8 | 生成 +5%，值得開（不影響品質） |
| 投機解碼：n-gram | | 54.9 | 1004 | 15.2 | 沒效果 |
| 投機解碼：Inkling DFlash2（llama.cpp） | | 12.4 vs 28.1 | 225 vs 230 | 24.8 vs 22.2 | **變慢 56%**，llama.cpp 上不要用；要用 Splash |
| n-cpu-moe（Gemma） | 10 層／20 層 | 43.0／36.9 | 397／265 | 11.4／7.3 | 用速度換記憶體：−22%／−33% 生成，讀提示 −62%／−74% |
| n-cpu-moe（Qwen3.6 llama.cpp） | 0／13／26／全 CPU | 58.3／48.0／37.4／24.8 | 1024／699／470／385 | 19.4／14.2／8.5／3.0 | 同上；舊 main 設定 26 比全 GPU 慢 36% |
| Splash 全專家 vs 專家限 8G（Qwen3.6） | auto／8G | 94.2／75.8 | 2064／1952 | 20.8／12.6 | 同樣省記憶體，Splash 比 llama.cpp n-cpu-moe 快很多（wired 約 13–14GB：75.8 vs 48.0 tok/s）。限 8G 時第一次短提示會慢（727 tok/s，專家還沒進記憶體） |
| MLX（Gemma 官方） | KV 8-bit | 54.3 | 失敗（沒回應） | 17.2 | 8k 提示失敗，不能用 |
| MLX | prefill step 4096 | 54.0 | 1344 vs 1514 | 21.3 | 變差 |

記憶體吃緊時有懸崖：Qwen3.6 `n-cpu-moe 13` 第一次跑時別的程式佔著記憶體，掉到 3.6 tok/s（最低剩 7%，swap），隔離後重跑是 48.0。原始檔都留著（`results/raw/tuning/q.ncmoe13.run1-thrash.json`）。

### 這台的最佳設定（綜合上面）

1. 引擎照模型選：Qwen／Inkling → Splash；Gemma／LFM → MLX 或 llama.cpp（要看圖或要關思考就 llama.cpp）；Bonsai → llama.cpp 或 PrismML 分支。
2. llama.cpp：`-fa on`，context 32k，KV 保持 f16，batch 預設，能用就加 MTP 頭。
3. 記憶體不夠時，先用 Splash 的 `--expert-memory 8G`，不要用 llama.cpp 的 `n-cpu-moe`。
4. 別同時載兩顆大模型。要常駐，用 S6（Qwen Splash 8G ＋ Bonsai）。
5. 目前 main（Gemma 4 26B-A4B 無審查，llama.cpp，總分 70.3）**沒有動**。如果只看文字聊天和寫程式，換成 Qwen3.6 無審查 on Splash 限 8G（83.5）更好；留 Gemma 的理由是看圖（Splash 是 `--language-only`）。**等 Alex 決定，沒有自動切。**

## 測量限制（誠實寫在這）

- Inkling-2-Mini 關不掉思考：`reasoning_effort=none/minimal/low` 都還是先想；`thinking_budget_tokens=0` 在 llama.cpp 會一直吐 `<|content_thinking|>` 空轉；Splash 的 `--reasoning-effort none` 也沒用。所以 Inkling 的聊天首字（2–4s）是含思考的數字，聊天分數偏低。
- LFM 在 MLX 上沒有關思考的開關，聊天首字 2.1s。LFM 在 llama.cpp 用 `thinking_budget_tokens=0` 關掉。
- 三組 MLX 結尾出現 `Killed: 9`：是測試腳本在 SIGINT 沒反應時用 `kill -9` 收伺服器，不是被系統殺掉。所有題目都完成、錯誤數 0，結果有效。
- Splash 每組只跑 6–9 分鐘：五個題組＋Pi 都有跑完，是真的快（DFlash2 加 prompt cache），結果有效。
- gemma4-it.llama 第一次跑時另有 5.5GB 的 llama-server 在跑（最低剩 7%），效能、中文、小說三題組已重跑取代。
- 品質分數是單一評分者人工打分，沒盲測。每項 3 次中位數，差距小的不要當真。
- 無審查版跟官方版量化不同，速度差不完全是無審查造成。
- 引擎版本：llama.cpp 1.1.0（build 12774）、PrismML 分支 prism-b12232、Splash 1.7.4、mlx-lm 0.32.2／mlx 0.32.5、Pi 1.7.0。
