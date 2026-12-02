# local-llm-bench

Mac mini（Apple M6、32GB）本機模型實測。每顆模型用最適合它的推論引擎跑，再跟 llama.cpp 對照。

測試還在跑，結果會一批一批推上來。主表和結論跑完才寫。

- 測什麼、怎麼重跑：[REPRODUCE.md](REPRODUCE.md)
- 機器規格：[HARDWARE.md](HARDWARE.md)
- 原始數字：[results/raw/](results/raw/)

## 已知的測量限制（會寫進最後的結論）
- Inkling-2-Mini 關不掉思考：`reasoning_effort=none`、`minimal`、`low` 都還是會先想。`thinking_budget_tokens=0` 在 llama.cpp 會讓它一直吐 `<|content_thinking|>` 空轉。所以 Inkling 的聊天／語音首字延遲是「含思考」的數字。
