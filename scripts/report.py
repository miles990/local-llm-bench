#!/usr/bin/env python3
"""report.py: results/raw/*.json -> results/summary.md + results/summary.json (main table + weighted score).
No weighted score (disabled by Alex): per-use best/fastest tables with raw numbers only."""
import glob, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
Q = json.load(open("results/quality.json")) if os.path.exists("results/quality.json") else {}
rows, skipped = [], []
FALSE_SIMP = {"件"}  # exists in Traditional too; early runs flagged it by mistake
def zh_bad(z):
    return sum(1 for x in z["runs"] if "error" in x or x.get("empty") or x.get("leak") or (set(x.get("simplified_chars") or []) - FALSE_SIMP))
for p in sorted(glob.glob("results/raw/*.json")):
    d = json.load(open(p))
    if "skipped" in d: skipped.append(d); continue
    if "client" not in d or not d.get("client"): continue
    c = d["client"]; pm = (c.get("perf") or {}).get("median", {}); m = d.get("mem") or {}
    after = (m.get("marks") or {}).get("mark0", {})
    def frac(s):
        try: a, b = s.split("/"); return int(a) / int(b) if int(b) else None
        except Exception: return None
    zh = c.get("zh") or {}; nv = c.get("novel") or {}; pe = d["pi"]["easy"]; pmu = d["pi"]["multi"]
    rows.append(dict(id=d["id"], model=d["model"], variant=d["variant"], quant=d["quant"], engine=d["engine"], ver=d.get("engine_version"),
        load_s=d["load_s"], free_after=after.get("free_pct"), min_free=m.get("min_free_pct"), wired=m.get("peak_wired_delta_gb"), rss=m.get("peak_rss_gb"),
        other=m.get("max_other_llm_gb"),
        ttft=pm.get("ttft_short_s"), pp=pm.get("pp_short_tps"), pp8k=pm.get("pp_8k_tps"), ttft8k=pm.get("ttft_8k_s"), tg=pm.get("tg_tps"),
        tools=(c.get("tools") or {}).get("score"), coding=(c.get("coding") or {}).get("score"), coding_s=(c.get("coding") or {}).get("median_wall_s"),
        pi_easy=pe["passed"], pi_easy_s=pe["median_wall_s"], pi_multi=pmu["passed"], pi_multi_s=pmu["median_wall_s"],
        zh_ttfc=zh.get("median_ttfc_s"), zh_total=zh.get("median_total_s"), zh_bad=f'{zh_bad(zh)}/{zh.get("n")}' if zh else None,
        novel_chars=nv.get("median_chars"), novel_tg=nv.get("median_tg_tps"),
        q_zh=(Q.get(d["id"]) or {}).get("zh"), q_novel=(Q.get(d["id"]) or {}).get("novel"), frac=frac))
# 不計加權分（Alex 決定）。每個用途分開列「最好」（品質原始指標）和「最快」（品質合格前提下的 tok/s、秒數），只放原始數字。
frac = lambda s: (lambda a, b: int(a) / int(b) if int(b) else 0)(*s.split("/")) if s else 0
nbad = lambda r: int(r["zh_bad"].split("/")[0]) if r["zh_bad"] else 99
for r in rows: r.pop("frac", None)
json.dump({"rows": rows, "skipped": skipped}, open("results/summary.json", "w"), indent=1, ensure_ascii=False)
H = ["組合", "模型", "版本", "量化", "引擎", "載入s", "載入後剩%", "最低剩%", "wired GB", "TTFT s", "讀提示 1k", "讀提示 8k", "生成 tok/s",
     "工具", "程式", "Pi 簡單", "Pi 多檔", "中文首字 s", "中文壞回覆", "小說 tok/s", "中文品質", "小說品質"]
L = ["| " + " | ".join(H) + " |", "|" + "---|" * len(H)]
for r in sorted(rows, key=lambda r: (r["model"], r["variant"], r["engine"])):
    v = [r["id"], r["model"], r["variant"], r["quant"], r["engine"], r["load_s"], r["free_after"], r["min_free"], r["wired"], r["ttft"], r["pp"], r["pp8k"], r["tg"],
         r["tools"], r["coding"], f'{r["pi_easy"]} · {r["pi_easy_s"]}s', f'{r["pi_multi"]} · {r["pi_multi_s"]}s', r["zh_ttfc"], r["zh_bad"], r["novel_tg"], r["q_zh"], r["q_novel"]]
    L.append("| " + " | ".join("" if x is None else str(x) for x in v) + " |")
out = ["# 主表（自動產生：scripts/report.py）", "", "數字都是 3 次的中位數。Pi 欄是「通過次數 · 中位秒數」。中文／小說品質是 1–5 的人工打分（單一評分者）。", ""] + L
if skipped: out += ["", "## 跳過的組合", ""] + [f'- {s["id"]}：{s["skipped"]}' for s in skipped]

def tbl(head, rs, cols):
    t = ["| 名次 | 組合 | " + " | ".join(head) + " |", "|---|---|" + "---|" * len(head)]
    for i, r in enumerate(rs[:3]): t.append(f"| {i+1} | {r['id']} | " + " | ".join(str(c(r)) for c in cols) + " |")
    return t + [""]
tools_ok = lambda r: frac(r["tools"]) >= 23 / 24
full = lambda r: tools_ok(r) and r["coding"] == "3/3" and r["pi_easy"] == "3/3" and r["pi_multi"] == "3/3"
out += ["", "## 各用途：最好與最快（只列原始數字，沒有分數）", "",
        "- 最好：看品質原始指標（通過率、人工評分）。同分的依序比下一個指標。前三名。",
        "- 最快：只在「品質合格」的組合裡比 tok/s 或秒數。各用途的合格條件寫在標題下。", ""]
# 聊天與語音
out += ["### 聊天與語音", "", "最好：中文品質評分高 → 壞回覆少 → 全程秒數短。最快合格條件：中文品質 ≥ 4 且壞回覆 ≤ 1/15。", ""]
cols = [lambda r: r["q_zh"], lambda r: r["zh_bad"], lambda r: r["zh_ttfc"], lambda r: r["zh_total"], lambda r: r["tg"]]
hd = ["中文品質", "壞回覆", "首字 s", "短回覆全程 s", "生成 tok/s"]
out += ["**最好**", ""] + tbl(hd, sorted([r for r in rows if r["q_zh"]], key=lambda r: (-r["q_zh"], nbad(r), r["zh_total"] or 99)), cols)
out += ["**最快**", ""] + tbl(hd, sorted([r for r in rows if (r["q_zh"] or 0) >= 4 and nbad(r) <= 1 and r["zh_total"]], key=lambda r: r["zh_total"]), cols)
# 寫程式與 Pi
out += ["### 寫程式與 Pi", "", "最好：工具呼叫 → 寫程式 → Pi 簡單 → Pi 多檔通過率，再比 Pi 多檔秒數。最快合格條件：工具 ≥ 23/24，寫程式、Pi 簡單、Pi 多檔都 3/3。", ""]
cols = [lambda r: r["tools"], lambda r: r["coding"], lambda r: f'{r["pi_easy"]} · {r["pi_easy_s"]}s', lambda r: f'{r["pi_multi"]} · {r["pi_multi_s"]}s', lambda r: r["tg"]]
hd = ["工具", "程式", "Pi 簡單", "Pi 多檔", "生成 tok/s"]
key = lambda r: (-frac(r["tools"]), -frac(r["coding"]), -frac(r["pi_easy"]), -frac(r["pi_multi"]), r["pi_multi_s"] or 9999)
out += ["**最好**", ""] + tbl(hd, sorted(rows, key=key), cols)
out += ["**最快**", ""] + tbl(hd, sorted([r for r in rows if full(r)], key=lambda r: (r["pi_multi_s"] or 9999, r["pi_easy_s"] or 9999)), cols)
# 小說與長文
out += ["### 小說與長文", "", "最好：小說品質評分高 → 簡體字漏出少（中文壞回覆）→ 生成快。最快合格條件：小說品質 ≥ 4。", ""]
cols = [lambda r: r["q_novel"], lambda r: r["zh_bad"], lambda r: r["novel_tg"], lambda r: r["novel_chars"]]
hd = ["小說品質", "中文壞回覆", "小說 tok/s", "字數"]
out += ["**最好**", ""] + tbl(hd, sorted([r for r in rows if r["q_novel"]], key=lambda r: (-r["q_novel"], nbad(r), -(r["novel_tg"] or 0))), cols)
out += ["**最快**", ""] + tbl(hd, sorted([r for r in rows if (r["q_novel"] or 0) >= 4 and r["novel_tg"]], key=lambda r: -r["novel_tg"]), cols)
# 讀長 prompt
out += ["### 讀長 prompt", "", "這項沒有獨立的品質指標。合格條件：工具 ≥ 23/24。最好＝讀 8k 提示 tok/s 最高；最快＝8k 提示首字秒數最短。", ""]
cols = [lambda r: r["pp8k"], lambda r: r["ttft8k"], lambda r: r["pp"], lambda r: r["tools"]]
hd = ["讀 8k tok/s", "8k 首字 s", "讀 1k tok/s", "工具"]
out += ["**最好**", ""] + tbl(hd, sorted([r for r in rows if tools_ok(r) and r["pp8k"]], key=lambda r: -r["pp8k"]), cols)
out += ["**最快**", ""] + tbl(hd, sorted([r for r in rows if tools_ok(r) and r["ttft8k"]], key=lambda r: r["ttft8k"]), cols)
# 看圖
VR = []
byid = {r["id"]: r for r in rows}
for pth in sorted(glob.glob("results/raw/vision/*.json")):
    v = json.load(open(pth))
    if "base_combo" not in v and "skipped" not in v: continue
    if "skipped" in v:
        VR.append({"id": v["id"], "skipped": v["skipped"]}); continue
    vis = v.get("vision") or {}; tx = (v.get("text") or {}).get("median", {}); base = byid.get(v["base_combo"]) or {}
    cat = lambda c: (lambda x: f'{x["correct"]}/{x["n"]}')((vis.get("by_category") or {}).get(c, {"correct": 0, "n": 0}))
    VR.append(dict(id=v["id"], model=v["model"], variant=v["variant"], engine=v["engine"], correct=vis.get("correct"), n=vis.get("n"),
                   ocr=cat("中文截圖 OCR"), chart=cat("圖表判讀"), ui=cat("UI 截圖描述"), photo=cat("照片物件辨識"),
                   ttft=vis.get("median_ttft_s"), vtg=vis.get("median_tg_tps"), total=vis.get("median_total_s"),
                   text_tg=tx.get("tg_tps"), text_pp8k=tx.get("pp_8k_tps"), base_tg=base.get("tg"), base_pp8k=base.get("pp8k"),
                   minfree_text=(v.get("mem_text") or {}).get("min_free_pct"), wired_text=(v.get("mem_text") or {}).get("peak_wired_delta_gb"),
                   minfree_vis=(v.get("mem_vision") or {}).get("min_free_pct"), wired_vis=(v.get("mem_vision") or {}).get("peak_wired_delta_gb"),
                   base_minfree=base.get("min_free"), base_wired=base.get("wired"), load_s=v.get("load_s")))
VOK = [r for r in VR if r.get("n")]
json.dump(VR, open("results/vision-summary.json", "w"), indent=1, ensure_ascii=False)
out += ["### 看圖", "", "12 題（中文截圖 OCR 3、圖表判讀 3、UI 截圖描述 3、照片物件辨識 3），每題有標準答案，各跑 3 輪＝36 次。題目和答案在 `prompts/vision/vision.json`。"
        "最好＝答對數最高 → 同分比第一個 token 時間。最快合格條件：答對 ≥ 33/36（≥ 92%）；比第一個 token 時間、再比生成 tok/s。", ""]
vh = ["答對", "OCR", "圖表", "UI", "照片", "第一個 token s", "整題 s", "生成 tok/s"]
vc = [lambda r: f'{r["correct"]}/{r["n"]}', lambda r: r["ocr"], lambda r: r["chart"], lambda r: r["ui"], lambda r: r["photo"], lambda r: r["ttft"], lambda r: r["total"], lambda r: r["vtg"]]
out += ["**最好**", ""] + tbl(vh, sorted(VOK, key=lambda r: (-r["correct"], r["ttft"] or 99)), vc)
out += ["**最快**", ""] + tbl(vh, sorted([r for r in VOK if r["correct"] >= 33], key=lambda r: (r["ttft"] or 99, -(r["vtg"] or 0))), vc)
out += ["看圖全部結果（含文字速度與記憶體，載了 mmproj 之後）：", "",
        "| 組合 | 模型／版本／引擎 | 答對 | OCR | 圖表 | UI | 照片 | 第一個 token s | 看圖生成 tok/s | 文字 tg（原 → 載 mmproj） | 文字 pp8k（原 → 載 mmproj） | 最低剩%（文字／看圖，原） | wired GB（文字／看圖，原） |", "|" + "---|" * 13]
for r in sorted(VR, key=lambda r: r["id"]):
    if "skipped" in r: out.append(f'| {r["id"]} | 起不來：{r["skipped"]} |' + " |" * 11); continue
    out.append(f'| {r["id"]} | {r["model"]}／{r["variant"]}／{r["engine"]} | {r["correct"]}/{r["n"]} | {r["ocr"]} | {r["chart"]} | {r["ui"]} | {r["photo"]} | {r["ttft"]} | {r["vtg"]} | '
               f'{r["base_tg"]} → {r["text_tg"]} | {r["base_pp8k"]} → {r["text_pp8k"]} | {r["minfree_text"]}／{r["minfree_vis"]}（{r["base_minfree"]}） | {r["wired_text"]}／{r["wired_vis"]}（{r["base_wired"]}） |')
out.append("")
# 常駐後備
cs = []
for pth in sorted(glob.glob("results/raw/coresident/*.json")):
    c = json.load(open(pth))
    if "set" not in c or c.get("failed") or "mem" not in c: continue
    pe = c.get("pi_easy_on_first") or []; ok = sum(1 for x in pe if x and x["passed"])
    first = c["combos"][0]; tg = lambda d, i: ((d.get(i) or {}).get("median") or {}).get("tg_tps")
    cs.append(dict(set=c["set"], combos=" + ".join(c["combos"]), minfree=c["mem"]["min_free_pct"], after=c["mem"]["marks"]["mark0"]["free_pct"], peak=c["mem"].get("peak_wired_gb"),
                   pi=f"{ok}/{len(pe)}", ok=ok == len(pe) and len(pe) > 0, solo=[(i, ((c["solo_while_others_loaded"].get(i) or {}).get("perf") or {}).get("median", {}).get("tg_tps")) for i in c["combos"]],
                   tog=[(i, tg(c["all_generating_together"], i)) for i in c["combos"]]))
out += ["### 常駐後備（同時載入兩顆以上）", "", "合格條件：載入後各自能回應、第一顆 Pi 簡單全過。起不來或 Pi 沒全過的組合不列（見下表「同時常駐」）。最好＝整個測試期間最低剩餘記憶體最高；最快＝全部同時生成時第一顆的 tok/s 最高。", ""]
good = [c for c in cs if c["ok"]]
fmt = lambda xs: "；".join(f"{i}: {v}" for i, v in xs)
for title, keyf in (("最好", lambda c: -c["minfree"]), ("最快", lambda c: -(c["tog"][0][1] or 0))):
    out += [f"**{title}**", "", "| 名次 | 組合 | 內容 | 最低剩% | 載入後剩% | 單獨 tok/s | 同時生成 tok/s | Pi 簡單 |", "|---|---|---|---|---|---|---|---|"]
    for i, c in enumerate(sorted(good, key=keyf)[:3]): out.append(f"| {i+1} | {c['set']} | {c['combos']} | {c['minfree']} | {c['after']} | {fmt(c['solo'])} | {fmt(c['tog'])} | {c['pi']} |")
    out.append("")
tl = []
for pth in sorted(glob.glob("results/raw/tuning/*.json")):
    t = json.load(open(pth))
    if "name" not in t: continue
    m = (t.get("perf") or {}).get("median") or {}; mm = t.get("mem") or {}
    tl.append(f"| {t['name']} | {t['what']} | {m.get('pp_short_tps')} | {m.get('pp_8k_tps')} | {m.get('tg_tps')} | {mm.get('min_free_pct')} | {mm.get('peak_wired_delta_gb')} |")
if tl: out += ["## 調校（只量速度和記憶體，3 次中位數）", "", "| 名稱 | 內容 | 讀提示 1k | 讀提示 8k | 生成 tok/s | 最低剩% | wired GB |", "|---|---|---|---|---|---|---|"] + tl + [""]
cl = []
for pth in sorted(glob.glob("results/raw/coresident/*.json")):
    c = json.load(open(pth))
    if "set" not in c or ("mem" not in c and not c.get("failed")): continue
    if c.get("failed"): cl.append(f"| {c['set']} | {' + '.join(c['combos'])} | 起不來：{c['failed']} | | | |"); continue
    mm = c["mem"]; sol = c["solo_while_others_loaded"]; tog = c["all_generating_together"]
    cl.append(f"| {c['set']} | {' + '.join(c['combos'])} | {mm['marks']['mark0']['free_pct']}% / 最低 {mm['min_free_pct']}% | " + "；".join(f"{i}: {(sol[i]['perf']['median']['tg_tps'])}" for i in c['combos']) + " | " + "；".join(f"{i}: {(tog[i] or {}).get('median',{}).get('tg_tps')}" for i in c['combos']) + f" | {sum(1 for x in c['pi_easy_on_first'] if x and x['passed'])}/{len(c['pi_easy_on_first'])} |")
if cl: out += ["## 同時常駐", "", "| 組合 | 內容 | 載入後剩餘 / 最低 | 只有一個在用 tok/s | 全部同時生成 tok/s | Pi 簡單（第一顆） |", "|---|---|---|---|---|---|"] + cl + [""]
open("results/summary.md", "w").write("\n".join(out) + "\n"); print("\n".join(out))
