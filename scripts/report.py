#!/usr/bin/env python3
"""report.py: results/raw/*.json -> results/summary.md + results/summary.json (main table + weighted score).
Weights live in WEIGHTS below and in README; change them and re-run to re-rank."""
import glob, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
Q = json.load(open("results/quality.json")) if os.path.exists("results/quality.json") else {}
# memory score = lowest system-free % seen during the whole run / 50 (capped at 1): headroom left while the model works.
WEIGHTS = {"chat_voice": 0.25, "coding_agent": 0.35, "novel": 0.15, "speed": 0.15, "memory": 0.10}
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
best = lambda k: max([r[k] for r in rows if r[k]] or [1])
btg, bpp, bnv = best("tg"), best("pp8k"), best("novel_tg")
bpi = min([r["pi_multi_s"] for r in rows if r["pi_multi_s"]] or [1])
clamp = lambda x: max(0.0, min(1.0, x))
for r in rows:
    f = r.pop("frac")
    ttfc_s = clamp((6.0 - (r["zh_total"] or 6.0)) / 5.5)  # whole short reply, seconds
    zh_ok = 1 - (f(r["zh_bad"]) or 0) if r["zh_bad"] else 0
    qzh = (r["q_zh"] / 5) if r["q_zh"] else zh_ok
    pi_runs = [x for x in (r["pi_easy"], r["pi_multi"])]
    pi_rate = sum((f(x) or 0) for x in pi_runs) / 2
    pi_speed = clamp(bpi / r["pi_multi_s"]) if r["pi_multi_s"] and (f(r["pi_multi"]) or 0) > 0 else 0
    s = {"chat_voice": 0.3 * ttfc_s + 0.2 * zh_ok + 0.5 * qzh,
         "coding_agent": 0.25 * (f(r["tools"]) or 0) + 0.25 * (f(r["coding"]) or 0) + 0.3 * pi_rate + 0.2 * pi_speed,
         "novel": 0.6 * ((r["q_novel"] / 5) if r["q_novel"] else 0) + 0.4 * clamp((r["novel_tg"] or 0) / bnv),
         "speed": 0.6 * clamp((r["tg"] or 0) / btg) + 0.4 * clamp((r["pp8k"] or 0) / bpp),
         "memory": clamp((r["min_free"] or 0) / 50)}
    r["scores"] = {k: round(v * 100, 1) for k, v in s.items()}
    r["overall"] = round(100 * sum(WEIGHTS[k] * s[k] for k in WEIGHTS), 1)
rows.sort(key=lambda r: -r["overall"])
json.dump({"weights": WEIGHTS, "rows": rows, "skipped": skipped}, open("results/summary.json", "w"), indent=1, ensure_ascii=False)
H = ["組合", "模型", "版本", "量化", "引擎", "載入s", "載入後剩%", "最低剩%", "wired GB", "TTFT s", "讀提示 1k", "讀提示 8k", "生成 tok/s",
     "工具", "程式", "Pi 簡單", "Pi 多檔", "中文首字 s", "中文壞回覆", "小說 tok/s", "綜合分"]
L = ["| " + " | ".join(H) + " |", "|" + "---|" * len(H)]
for r in rows:
    v = [r["id"], r["model"], r["variant"], r["quant"], r["engine"], r["load_s"], r["free_after"], r["min_free"], r["wired"], r["ttft"], r["pp"], r["pp8k"], r["tg"],
         r["tools"], r["coding"], f'{r["pi_easy"]} · {r["pi_easy_s"]}s', f'{r["pi_multi"]} · {r["pi_multi_s"]}s', r["zh_ttfc"], r["zh_bad"], r["novel_tg"], r["overall"]]
    L.append("| " + " | ".join("" if x is None else str(x) for x in v) + " |")
S = ["| 組合 | " + " | ".join(WEIGHTS) + " | 綜合 |", "|" + "---|" * (len(WEIGHTS) + 2)]
for r in rows: S.append(f'| {r["id"]} | ' + " | ".join(str(r["scores"][k]) for k in WEIGHTS) + f' | {r["overall"]} |')
out = ["# 主表（自動產生：scripts/report.py）", "", "數字都是 3 次的中位數。Pi 欄是「通過次數 · 中位秒數」。", ""] + L + ["", "## 分項分數（0–100）", ""] + S
if skipped: out += ["", "## 跳過的組合", ""] + [f'- {s["id"]}：{s["skipped"]}' for s in skipped]

def top(key, n=5, rev=True):
    return sorted(rows, key=lambda r: -r["scores"][key])[:n]
out += ["", "## 各用途排名（分項分數，高到低）", ""]
for k, title in (("chat_voice", "聊天／語音"), ("coding_agent", "寫程式／Pi agent"), ("novel", "小說／長文"), ("speed", "速度")):
    out += [f"### {title}", "", "| 名次 | 組合 | 分數 |", "|---|---|---|"] + [f"| {i+1} | {r['id']} | {r['scores'][k]} |" for i, r in enumerate(top(k, 6))] + [""]
# fastest per use (raw numbers)
fast = lambda key, rev=False, filt=lambda r: True: sorted([r for r in rows if r[key] is not None and filt(r)], key=lambda r: r[key], reverse=rev)[:3]
out += ["### 最快（原始數字，只列品質過關的：工具 ≥ 23/24）", "",
        "- 聊天首字最快：" + "、".join(f"{r['id']} {r['zh_ttfc']}s" for r in fast("zh_ttfc", False, lambda r: r["zh_bad"] and int(r["zh_bad"].split("/")[0]) <= 1)),
        "- 生成最快：" + "、".join(f"{r['id']} {r['tg']} tok/s" for r in fast("tg", True)),
        "- Pi 多檔最快且 3/3：" + "、".join(f"{r['id']} {r['pi_multi_s']}s" for r in fast("pi_multi_s", False, lambda r: r["pi_multi"] == "3/3")),
        "- 讀 8k 提示最快：" + "、".join(f"{r['id']} {r['pp8k']} tok/s" for r in fast("pp8k", True)), ""]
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
