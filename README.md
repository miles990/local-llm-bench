# local-llm-bench

Mac mini（Apple M6、32GB）上跑本機模型的實測。每顆模型用最適合它的引擎跑，再跟 llama.cpp 對照。
19 個模型×引擎組合＋1 個變體（Splash 專家限 8G），加上 24 個調校設定、6 組同時常駐。全部數字、原始 JSON 和重跑指令都在這個 repo。

- 完整主表（含記憶體、各用途最好／最快、調校、常駐）：[results/summary.md](results/summary.md)
- 機器規格與限制：[HARDWARE.md](HARDWARE.md)
- 從零重跑：[REPRODUCE.md](REPRODUCE.md)
- 測完後 Mac mini 上哪些檔可以清：[CLEANUP.md](CLEANUP.md)
- 原始數字：[results/raw/](results/raw/)（每組合一個 JSON，調校在 `tuning/`，常駐在 `coresident/`）

## 目前這台機器的正式環境（2026-12-02 20:30 起，Alex 選的）

- **main**＝Qwen3.6-35B-A3B 無審查版（HauhauCS Aggressive IQ4_XS），Splash 跑、開看圖（`--mmproj`）、`--expert-memory 8G`、64K 上下文；小說走同一顆。
- **常駐備援**＝Bonsai 2.5 27B 無審查版（PrismML 分支，PTQ1_0，埠 8850）。對應推薦組合 S6。
- **寫程式**：`llm-main.sh inkling` 把 main 切成 Inkling-2-Mini 無審查版（Splash，含看圖），`llm-main.sh qwen` 切回。
- **Gemma 4 26B-A4B 已全部刪除**（官方與無審查版，沒有退路）。
- **2026-12-02 20:45 追加刪除**（Alex：「剩下的全刪」）：Inkling 官方 IQ4_NL（17.63GB，mmproj 有留）、pi LoRA（兩份各 0.03GB）、Gemma MTP（0.25GB）、Bonsai 官方 Q2_0（8.30GB，門牌不再退到 `bonsai-q2`）。這批釋放 26.24GB。刪除清單與重新下載見 [CLEANUP.md](CLEANUP.md)；下面表格裡已刪模型的數字是刪除前量的，要重跑得先照 CLEANUP.md 重新下載。
- 換 main 之後經 8800 門牌實測（[results/raw/cutover/](results/raw/cutover/)）：生成 73.9 tok/s、1.1k prompt 首字 1.7s、8k prompt 3.9s（1,968 tok/s）、語音式中文首字 0.06s（0 筆空回覆）、工具 24/24、看圖 11/12（單張首字 1.7s；錯的一題是照片題答「自行车」簡體字）、Pi 簡單 3/3（17–22s）；Qwen＋Bonsai 同時在記憶體時系統剩 14–22%。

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
| Gemma 4 26B-A4B | 無審查 | llama.cpp | 55.6 | 1038 | 2/3·326s | — | — | — | 沒有現成 MLX 無審查版，只測 llama.cpp（原 main，已刪除） |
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

### 各用途：最好與最快（只有原始數字，沒有加權分）

- **最好**＝看品質原始指標（通過率、人工評分 1–5）。
- **最快**＝只在品質合格的組合裡比 tok/s 或秒數。合格條件在表裡。
- 前三名完整表（含所有欄位）在 [results/summary.md](results/summary.md)，由 `python3 scripts/report.py` 從 `results/raw/` 產生。
- 中文／小說品質是單一評分者人工打分、沒盲測，差 0.5 分當成雜訊。每項 3 次中位數。

| 用途 | | 組合（模型／版本／量化／引擎） | 品質原始指標 | 速度原始數字 |
|---|---|---|---|---|
| 聊天與語音 | 最好 | Qwen3.6-35B-A3B 無審查／IQ4_XS／Splash＋DFlash2（`qwen36-unc.splash`） | 中文品質 4.5、壞回覆 0/15 | 首字 0.03s、短回覆全程 0.38s、93.4 tok/s |
| | 最快 | 同上（合格條件：中文品質 ≥ 4 且壞回覆 ≤ 1/15） | 同上 | 同上 |
| | 同分的 | `qwen36.splash`（官方）、`qwen36-unc.llama`、`qwen36-unc.splash8g` 也是 4.5、0/15 | | 首字 0.04／0.04／0.06s；全程 0.50／0.43／0.65s 以內 |
| 寫程式與 Pi | 最好 | Inkling-2-Mini 無審查／IQ4_XS／Splash＋DFlash2（`inkling-unc.splash`） | 工具 24/24、程式 3/3、Pi 簡單 3/3、Pi 多檔 3/3 | Pi 簡單 8s、Pi 多檔 29s、52.0 tok/s |
| | 最快 | 同上（合格條件：工具 ≥ 23/24，程式、Pi 簡單、Pi 多檔都 3/3） | 同上 | 同上 |
| | 同樣全過的 | `inkling.splash`（官方）、`inkling-pi.llama` | 都 3/3 | Pi 多檔 49s、73s |
| | 一顆也能聊天的 | `qwen36-unc.splash` | 工具 24/24、程式 2/3、Pi 簡單 3/3、Pi 多檔 3/3 | Pi 簡單 8s、Pi 多檔 29s |
| 小說與長文 | 最好 | Qwen3.6 官方／UD-IQ4_XS／Splash（`qwen36.splash`） | 小說品質 4.5、壞回覆 0/15 | 50.4 tok/s |
| | 最快 | Qwen3.6 無審查／IQ4_XS／Splash（`qwen36-unc.splash`，合格條件：小說品質 ≥ 4） | 小說品質 4.0 | 61.6 tok/s |
| 讀長 prompt | 最好 | LFM2.5-24B-A2B 官方／MLX 4bit／mlx-lm（`lfm25.mlx`）。合格條件：工具 ≥ 23/24（這項沒有獨立品質指標） | 工具 23/24；中文品質 3、小說 2.5 | 讀 8k 2686 tok/s |
| | 最快（8k 首字） | 同上 | | 8k 首字 3.01s |
| | 次選 | `qwen36.splash` | 工具 24/24、中文品質 4.5 | 讀 8k 2343 tok/s、首字 3.29s |
| 看圖 | 最好 | 8 組全部 36/36（OCR 9/9、圖表 9/9、UI 9/9、照片 9/9），**分不出高下**：Gemma 4 無審查、Qwen3.6 無審查（llama.cpp、Splash、Splash 8G）、Inkling 官方與無審查（llama.cpp、Splash）。這套題對這幾顆太簡單 | 答對 36/36 | 第一個 token 最短的是 `vqwen-unc.splash` 0.38s |
| | 最快（合格＝答對 ≥ 33/36） | Qwen3.6 無審查／IQ4_XS／Splash 全專家＋mmproj（`vqwen-unc.splash`） | 36/36 | 第一個 token 0.38s、整題 0.46s、119 tok/s |
| | 次快 | Inkling／Splash＋mmproj（官方 0.53s·59 tok/s；無審查 0.54s·62 tok/s）；llama.cpp 上最快是 Gemma 4 無審查 1.09s·65 tok/s | 36/36 | |
| 常駐後備 | 最好 | S6：Qwen3.6 無審查（Splash 限 8G）＋ Bonsai 無審查（PrismML）。合格條件：兩顆都能回應、第一顆 Pi 簡單 3/3 | 最低剩 11%、Pi 簡單 3/3 | 單獨 80.4／20.0 tok/s；同時生成 26.4／20.1 |
| | 最快 | 同上（合格的只有 S6 和 S1） | 同上 | 同時生成第一顆 26.4 tok/s |
| | 另一組合格的 | S1：Gemma 無審查（llama.cpp）＋ Bonsai 無審查 | 最低剩 7%、Pi 簡單 3/3 | 單獨 55.9／20.2；同時生成 13.4／20.4 |

補充（原始數字，不是排名）：
- 一顆模型做全部：Qwen3.6 無審查，Splash 限 8G（`qwen36-unc.splash8g`）。生成 75.8 tok/s、聊天中文品質 4.5（壞回覆 0/15）、小說品質 4.0、程式 2/3、Pi 簡單 3/3·19s、Pi 多檔 3/3·49s，整個測試最低剩 43%（全專家版最低剩 14%）。
- 分用途（聊天／小說用 Qwen，寫程式換 Inkling）跟上面的差別：寫程式的程式題 2/3→3/3、Pi 多檔 49s→29s；代價是 Splash 不能同時載兩顆（Inkling 要 ≥12.7GB），換一次要等 9–18 秒載入。
- 換之前的 main（`gemma4-unc.llama`，已刪除）：生成 55.6 tok/s、Pi 簡單 3/3·67s、Pi 多檔 2/3·326s、中文品質 3.5、小說品質 4.0。
- Inkling 關不掉思考，聊天首字 2.2–4.4s（含思考），所以沒有進聊天名單。

### 看圖（Gemma、Qwen、Inkling 都能看，Splash 也能）

測項：12 題，4 類各 3 題（中文截圖 OCR、圖表判讀、UI 截圖描述、照片物件辨識），每題都有標準答案，每個設定跑 3 輪＝36 次。題目、答案、圖片在 [prompts/vision/](prompts/vision/)（`vision.json` 有標準答案和比對規則；前 9 張圖是 `scripts/make-vision-images.py` 畫的，3 張照片是公有領域，來源在 `SOURCES.md`）；程式是 `scripts/vision.py`，一鍵跑是 `scripts/vision-run.sh <id>`。每次請求前面加隨機字串，避免吃到提示快取，所以「第一個 token」包含讀圖時間。llama.cpp 加 `--mmproj`；Splash 加 `--mmproj`、拿掉 `--language-only`。

| 設定 | 答對 | OCR／圖表／UI／照片 | 第一個 token | 看圖生成 | 文字 tg：沒掛 mmproj → 掛了 | 文字 pp8k：沒掛 → 掛了 | 最低剩%：沒掛 → 掛了（看圖時） |
|---|---|---|---|---|---|---|---|
| Qwen3.6 無審查／Splash 全專家 | 36/36 | 9/9 各類 | 0.38s | 119.3 tok/s | 93.4 → 94.9 | 2004 → 2071 | 14 → 19（14） |
| Qwen3.6 無審查／Splash 限 8G | 36/36 | 9/9 各類 | 1.54s | 60.6 tok/s | 75.8 → 75.0 | 1981 → 1961 | 43 → 43（39） |
| Qwen3.6 無審查／llama.cpp | 36/36 | 9/9 各類 | 1.27s | 69.0 tok/s | 60.5 → 58.4 | 1051 → 1055 | 13 → 17（10） |
| Inkling 官方／Splash | 36/36 | 9/9 各類 | 0.53s | 59.0 tok/s | 51.6 → 47.8 | 991 → 952 | 18 → 26（18） |
| Inkling 無審查／Splash | 36/36 | 9/9 各類 | 0.54s | 61.7 tok/s | 52.0 → 49.0 | 963 → 969 | 25 → 34（26） |
| Inkling 官方／llama.cpp | 36/36 | 9/9 各類 | 2.01s | 28.6 tok/s | 28.9 → 27.8 | 230 → 228 | 10 → 7（9） |
| Inkling 無審查／llama.cpp | 36/36 | 9/9 各類 | 1.92s | 29.7 tok/s | 29.1 → 29.7 | 231 → 231 | 13 → 28（12） |
| Gemma 4 無審查／llama.cpp（原 main，已刪除） | 36/36 | 9/9 各類 | 1.09s | 64.6 tok/s | 55.6 → 56.2 | 1038 → 1038 | 18 → 22（14） |

- **正確率沒有差別**：8 組全部 36/36。這套題太簡單，分不出誰比較會看圖。想比的話要換更難的題（小字、密集表格、多張圖）。
- **看圖速度差在引擎**：Splash＋DFlash2 的第一個 token 比 llama.cpp 快 3 倍（Qwen 0.38 vs 1.27s；Inkling 0.53 vs 2.01s）。Splash 限 8G 的專家會讓讀圖變慢（1.54s），因為讀圖那段要把還沒進記憶體的專家調進來。
- **Qwen 改 llama.cpp 加 mmproj 的文字速度**：生成 60.5 → 58.4 tok/s（−3%），讀 8k 提示 1051 → 1055，沒差。對照 Splash（加 mmproj、沒有 `--language-only`）：生成 94.9、讀 8k 2071，跟原本 `--language-only` 的 93.4／2004 一樣。所以掛上 mmproj 對文字速度和記憶體沒有可見的影響，本表「最低剩%」是不同次跑的結果，差幾個百分點是雜訊。
- 第一輪我把照片題問成「男孩旁邊是什麼交通工具」，Qwen 回答「汽車」（右邊真的有一輛老車），是題目有歧義。改成「男孩手扶著的是什麼交通工具」之後 8 組全部重跑；第一輪結果留在 `results/raw/vision/first-pass-ambiguous-bicycle-question/`。
- 照片題的貓那張其實是石版畫，不是照片（來源有標）。

### 為什麼先前說 Splash 不能看圖：是我們的測試設定，不是 Splash 的限制

Splash 1.7.4 支援看圖：
- `splash serve --help` 有 `--mmproj FILE`（本機 GGUF 的視覺投影檔，要搭配 `--model-dir`）和 `--max-image-pixels`。
- `--language-only` 的說明是「skip vision preparation and loading; image and PDF input is refused」。開了它，伺服器對圖片請求回 400「this model is serving without vision」（原始碼 `server/chat_messages.py`）。同時給 `--mmproj` 和 `--language-only` 會直接報錯（`install/launcher.py`）。
- GGUF 模型沒給 `--mmproj` 時只跑文字。MLX 模型的視覺權重在檢查點裡，預設就開。
- Splash 引擎有 `vision-check` 子指令（`splash vision-check gguf gguf CONFIG ROOT`），載入時會做同樣的視覺權重檢查（`install/upstream.py` 的 `check_vision`）。我沒有單獨跑 `vision-check`（它要目標的 config 和視覺塔路徑），而是直接載入：Qwen 和 Inkling 的 mmproj 載入都沒報錯，日誌有 `vision_patchify`、`vision_qkv_prepare` 等 Metal pipeline，圖片請求也都答對。

`scripts/serve.sh` 當初寫死了 `--language-only`，目的只是讓主表的文字測試條件單純（不載視覺權重）。這是這個 repo 的測試選擇，所以主表裡的 Splash 數字都是文字模式。現在 `serve.sh` 有環境變數 `SPLASH_MMPROJ=<檔案>`，設了就改用 `--mmproj`、不加 `--language-only`。Alex 正在用的 Splash（qwen）也沒有加 `--language-only`。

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

**常駐建議**：Qwen3.6 無審查（Splash 8G）當主力，加一顆 Bonsai 當輕量備援（S6）。要用 Inkling 寫程式時，先停 Qwen 再開 Inkling（換模型 9–18 秒）。（Gemma 已刪，S1 只剩紀錄。）**不要**同時放 Gemma＋Qwen／Inkling。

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

1. 引擎照模型選：Qwen／Inkling → Splash；Gemma／LFM → MLX 或 llama.cpp（要關思考就 llama.cpp）；Bonsai → llama.cpp 或 PrismML 分支。
2. llama.cpp：`-fa on`，context 32k，KV 保持 f16，batch 預設，能用就加 MTP 頭。
3. 記憶體不夠時，先用 Splash 的 `--expert-memory 8G`，不要用 llama.cpp 的 `n-cpu-moe`。
4. 別同時載兩顆大模型。要常駐，用 S6（Qwen Splash 8G ＋ Bonsai）。
5. 原 main（Gemma 4 26B-A4B 無審查，llama.cpp）已由 Alex 決定換成 Qwen3.6 無審查 on Splash 並刪除 Gemma 檔（見「目前這台機器的正式環境」）。換的理由：聊天中文品質 4.5 vs 3.5、Pi 多檔 3/3·29–49s vs 2/3·326s、生成 76–93 vs 55.6 tok/s；看圖三顆都 36/36。

## 測量限制（誠實寫在這）

- Inkling-2-Mini 關不掉思考：`reasoning_effort=none/minimal/low` 都還是先想；`thinking_budget_tokens=0` 在 llama.cpp 會一直吐 `<|content_thinking|>` 空轉；Splash 的 `--reasoning-effort none` 也沒用。所以 Inkling 的聊天首字（2–4s）是含思考的數字，聊天分數偏低。
- LFM 在 MLX 上沒有關思考的開關，聊天首字 2.1s。LFM 在 llama.cpp 用 `thinking_budget_tokens=0` 關掉。
- 三組 MLX 結尾出現 `Killed: 9`：是測試腳本在 SIGINT 沒反應時用 `kill -9` 收伺服器，不是被系統殺掉。所有題目都完成、錯誤數 0，結果有效。
- Splash 每組只跑 6–9 分鐘：五個題組＋Pi 都有跑完，是真的快（DFlash2 加 prompt cache），結果有效。
- gemma4-it.llama 第一次跑時另有 5.5GB 的 llama-server 在跑（最低剩 7%），效能、中文、小說三題組已重跑取代。
- 品質分數是單一評分者人工打分，沒盲測。每項 3 次中位數，差距小的不要當真。
- 無審查版跟官方版量化不同，速度差不完全是無審查造成。
- 引擎版本：llama.cpp 1.1.0（build 12774）、PrismML 分支 prism-b12232、Splash 1.7.4、mlx-lm 0.32.2／mlx 0.32.5、Pi 1.7.0。
