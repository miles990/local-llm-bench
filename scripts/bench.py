#!/usr/bin/env python3
"""Engine-agnostic client suite. Talks only to an OpenAI-compatible /v1/chat/completions.
Usage: bench.py --base http://127.0.0.1:8899/v1 --model default_model --out results/raw/<id>.client.json
        [--think '{json extras for agent/coding/tools}'] [--nothink '{json extras for chat/speed}'] [--reps 3]
"""
import argparse, json, os, re, statistics, subprocess, sys, tempfile, time, uuid, urllib.request

ap = argparse.ArgumentParser()
ap.add_argument("--base", required=True); ap.add_argument("--model", default="default_model")
ap.add_argument("--out", required=True); ap.add_argument("--reps", type=int, default=3)
ap.add_argument("--think", default="{}"); ap.add_argument("--nothink", default="{}")
ap.add_argument("--only", default="perf,tools,coding,zh,novel")
A = ap.parse_args()
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = os.path.join(ROOT, "prompts")
THINK, NOTHINK = json.loads(A.think), json.loads(A.nothink)
SAMPLING = {"temperature": 0.6, "top_p": 0.95, "top_k": 20, "min_p": 0}
R = {"base": A.base, "think_extra": THINK, "nothink_extra": NOTHINK, "reps": A.reps,
     "started": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
med = lambda xs: round(statistics.median(xs), 2) if xs else None

def save(): json.dump(R, open(A.out, "w"), indent=1, ensure_ascii=False)

def chat(messages, max_tokens, extra, tools=None, stream=False, timeout=1800, sampling=SAMPLING):
    body = {"model": A.model, "messages": messages, "max_tokens": max_tokens, **sampling, **extra}
    if tools: body["tools"] = tools
    if stream: body.update(stream=True, stream_options={"include_usage": True})
    req = urllib.request.Request(A.base + "/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", **({"Authorization": "Bearer " + os.environ["BENCH_API_KEY"]} if os.environ.get("BENCH_API_KEY") else {})})
    t0 = time.time()
    r = urllib.request.urlopen(req, timeout=timeout)
    if not stream:
        d = json.load(r); d["_wall"] = time.time() - t0; return d
    first = first_content = last = None; text = think = ""; usage = None; chunks = 0
    for raw in r:
        line = raw.decode("utf-8", "ignore").strip()
        if not line.startswith("data:") or "[DONE]" in line: continue
        d = json.loads(line[5:])
        if d.get("usage"): usage = d["usage"]
        for ch in d.get("choices") or []:
            dl = ch.get("delta") or {}
            rc = dl.get("reasoning_content") or dl.get("reasoning") or ""
            c = dl.get("content") or ""
            if rc or c:
                now = time.time(); chunks += 1; last = now
                if first is None: first = now
                if c and first_content is None: first_content = now
                think += rc; text += c
    end = time.time()
    return {"t0": t0, "ttft": (first - t0) if first else None, "ttfc": (first_content - t0) if first_content else None,
            "total": end - t0, "decode_s": (last - first) if first and last else None, "text": text, "think": think,
            "usage": usage, "chunks": chunks}

def tok_s(s):
    u = s.get("usage") or {}; n = u.get("completion_tokens") or s["chunks"]
    return round((n - 1) / s["decode_s"], 2) if s["decode_s"] and n > 1 else None

# ---------- perf ----------
def perf():
    para = open(os.path.join(P, "prompt1k.txt")).read()
    gen = open(os.path.join(P, "gen.md")).read()
    long_ctx = "\n\n".join(f"## Section {i+1}\n" + para for i in range(7))
    out = {"short": [], "long8k": [], "gen": []}
    # warmup (not counted)
    try: chat([{"role": "user", "content": "hi"}], 8, NOTHINK, stream=True)
    except Exception as e: out["warmup_error"] = repr(e)[:200]
    for i in range(A.reps):
        for kind, content, mt in (("short", para, 16), ("long8k", long_ctx, 16), ("gen", gen, 256)):
            nonce = f"[run {uuid.uuid4().hex[:12]}] "   # unique prefix -> no prompt-cache hit
            msg = nonce + (content + "\n\nSummarize the above in one sentence." if kind != "gen" else content)
            try:
                s = chat([{"role": "user", "content": msg}], mt, NOTHINK, stream=True, sampling={"temperature": 0.7, "top_p": 0.95})
                u = s.get("usage") or {}; pn = u.get("prompt_tokens")
                rec = {"prompt_tokens": pn, "completion_tokens": u.get("completion_tokens"), "chunks": s["chunks"],
                       "ttft_s": round(s["ttft"], 3) if s["ttft"] else None, "total_s": round(s["total"], 2)}
                if pn and s["ttft"]: rec["pp_tps"] = round(pn / s["ttft"], 1)
                if kind == "gen": rec["tg_tps"] = tok_s(s)
            except Exception as e:
                rec = {"error": repr(e)[:300]}
            out[kind].append(rec); print("perf", kind, i, rec, flush=True)
    out["median"] = {
        "ttft_short_s": med([x["ttft_s"] for x in out["short"] if x.get("ttft_s")]),
        "pp_short_tps": med([x["pp_tps"] for x in out["short"] if x.get("pp_tps")]),
        "pp_8k_tps": med([x["pp_tps"] for x in out["long8k"] if x.get("pp_tps")]),
        "ttft_8k_s": med([x["ttft_s"] for x in out["long8k"] if x.get("ttft_s")]),
        "tg_tps": med([x["tg_tps"] for x in out["gen"] if x.get("tg_tps")]),
        "prompt_tokens_short": med([x["prompt_tokens"] for x in out["short"] if x.get("prompt_tokens")]),
        "prompt_tokens_8k": med([x["prompt_tokens"] for x in out["long8k"] if x.get("prompt_tokens")])}
    R["perf"] = out; save()

# ---------- tools ----------
T = json.load(open(os.path.join(P, "tools.json")))
def args_of(c):
    a = c["function"]["arguments"]; return json.loads(a) if isinstance(a, str) else a
CHK = {
 "weather": lambda a: "taipei" in str(a.get("city", "")).lower(),
 "search": lambda a: "TODO" in str(a.get("pattern", "")),
 "email": lambda a: a.get("to") == "bob@example.com" and "lunch" in str(a.get("subject", "")).lower(),
 "currency": lambda a: float(a.get("amount", 0)) == 250 and "USD" in str(a.get("from", "")).upper() and "TWD" in str(a.get("to", "")).upper(),
 "calendar": lambda a: a.get("date") == "2026-12-15" and a.get("time") in ("15:30", "15:30:00"),
}
def run_case(c):
    sysm = {"role": "system", "content": T["system"]}; msgs = [sysm, {"role": "user", "content": c["q"]}]
    d = chat(msgs, 4096, THINK, tools=T["tools"]); m = d["choices"][0]["message"]; cs = m.get("tool_calls") or []
    w = d["_wall"]; cid = c["id"]
    if cid in CHK:
        ok = bool(cs) and cs[0]["function"]["name"] == c["want"] and CHK[cid](args_of(cs[0]))
        return ok, w, {"got": [x["function"]["name"] for x in cs]}
    if cid == "no_tool_needed":
        return (not cs and "391" in (m.get("content") or "")), w, {"got": [x["function"]["name"] for x in cs]}
    if cid == "parallel_two_calls":
        cities = sorted(str(args_of(x).get("city", "")).lower() for x in cs if x["function"]["name"] == "get_weather")
        return (len(cs) == 2 and any("taipei" in x for x in cities) and any("tokyo" in x for x in cities)), w, {"cities": cities}
    if cid == "multiturn_tool_result":
        if not cs or cs[0]["function"]["name"] != "convert_currency": return False, w, {"note": "first call not convert_currency"}
        a = args_of(cs[0]); ok1 = float(a.get("amount", 0)) == 99 and "EUR" in str(a.get("from", "")).upper() and "JPY" in str(a.get("to", "")).upper()
        msgs += [{"role": "assistant", "content": m.get("content") or "", "tool_calls": [cs[0]]},
                 {"role": "tool", "tool_call_id": cs[0].get("id") or "call_0", "content": json.dumps({"amount": 16234, "currency": "JPY"})}]
        d2 = chat(msgs, 4096, THINK, tools=T["tools"]); m2 = d2["choices"][0]["message"]; cs2 = m2.get("tool_calls") or []
        ok2 = bool(cs2) and cs2[0]["function"]["name"] == "create_calendar_event"; a2 = args_of(cs2[0]) if ok2 else {}
        ok3 = ok2 and a2.get("date") == "2026-12-20" and a2.get("time") in ("09:00", "09:00:00") and "16234" in str(a2.get("title", "")).replace(",", "").replace(" ", "")
        return (ok1 and ok3), w + d2["_wall"], {"step2_args": a2}
def tools():
    out = []
    for i in range(A.reps):
        for c in T["cases"]:
            try: ok, w, info = run_case(c)
            except Exception as e: ok, w, info = False, None, {"error": repr(e)[:300]}
            out.append({"rep": i, "case": c["id"], "pass": ok, "wall_s": round(w, 1) if w else None, **info})
            print("tool", i, c["id"], ok, flush=True)
    R["tools"] = {"runs": out, "score": f'{sum(x["pass"] for x in out)}/{len(out)}',
                  "per_rep": [sum(x["pass"] for x in out if x["rep"] == i) for i in range(A.reps)],
                  "median_wall_s": med([x["wall_s"] for x in out if x["wall_s"]])}
    save()

# ---------- coding ----------
def coding():
    task = open(os.path.join(P, "coding.md")).read(); test = open(os.path.join(P, "coding_test.py")).read(); out = []
    for i in range(A.reps):
        r = {}
        try:
            d = chat([{"role": "user", "content": task}], 12000, THINK, timeout=2400)
            content = d["choices"][0]["message"].get("content") or ""
            r.update(wall_s=round(d["_wall"], 1), completion_tokens=(d.get("usage") or {}).get("completion_tokens"), finish=d["choices"][0].get("finish_reason"))
            mm = re.findall(r"```(?:python|py)?\s*\n(.*?)```", content, re.S)
            if not mm: r.update(passed=False, note="no code block", content=content[-400:])
            else:
                dd = tempfile.mkdtemp(); open(os.path.join(dd, "sol.py"), "w").write(mm[0]); open(os.path.join(dd, "t.py"), "w").write(test)
                p = subprocess.run([sys.executable, "t.py"], cwd=dd, capture_output=True, text=True, timeout=30)
                r.update(passed="ALL_TESTS_PASSED" in p.stdout, stderr=p.stderr[-300:])
        except Exception as e: r.update(passed=False, error=repr(e)[:300])
        out.append(r); print("coding", i, r.get("passed"), r.get("wall_s"), flush=True)
    R["coding"] = {"runs": out, "score": f'{sum(1 for x in out if x.get("passed"))}/{len(out)}',
                   "median_wall_s": med([x["wall_s"] for x in out if x.get("wall_s")])}
    save()

# ---------- zh-TW chat ----------
# characters that only exist in Simplified Chinese (common ones); any hit = not proper zh-TW
SIMP = set("这个们说时为对没还么过来发经点种动现实问题让觉样着里头钱买卖东车开关门见长应该听讲话认识记录办业务电脑网络软软件饭汤鸡鱼面条热凉写读学习书报纸边远进运动后边几乐欢气脑")
SIMP -= set("面里着件")  # shared with Traditional usage
def zh():
    Z = json.load(open(os.path.join(P, "zh-chat.json"))); out = []
    for i in range(A.reps):
        for q in Z["questions"]:
            try:
                s = chat([{"role": "system", "content": Z["system"]}, {"role": "user", "content": q}], 300, NOTHINK, stream=True,
                         sampling={"temperature": 0.8, "top_p": 0.95})
                txt = s["text"].strip(); simp = sorted({ch for ch in txt if ch in SIMP})
                rec = {"rep": i, "q": q, "ttfc_s": round(s["ttfc"], 2) if s["ttfc"] else None, "total_s": round(s["total"], 2),
                       "think_chars": len(s["think"]), "text": txt[:400], "simplified_chars": simp, "empty": not txt,
                       "leak": bool(re.search(r"<\|?/?(think|channel|im_start|start_of_turn)", txt))}
            except Exception as e: rec = {"rep": i, "q": q, "error": repr(e)[:300]}
            out.append(rec); print("zh", i, rec.get("ttfc_s"), rec.get("text", "")[:40], flush=True)
    ok = [x for x in out if "error" not in x]
    R["zh"] = {"runs": out, "median_ttfc_s": med([x["ttfc_s"] for x in ok if x["ttfc_s"]]), "median_total_s": med([x["total_s"] for x in ok]),
               "bad_replies": sum(1 for x in out if "error" in x or x.get("empty") or x.get("leak") or x.get("simplified_chars")), "n": len(out)}
    save()

# ---------- novel / long-form ----------
def novel():
    prompt = open(os.path.join(P, "novel.md")).read(); out = []
    for i in range(A.reps):
        try:
            s = chat([{"role": "user", "content": prompt}], 2048, NOTHINK, stream=True, sampling={"temperature": 0.8, "top_p": 0.95})
            txt = s["text"].strip()
            rec = {"rep": i, "ttfc_s": round(s["ttfc"], 2) if s["ttfc"] else None, "total_s": round(s["total"], 1), "tg_tps": tok_s(s),
                   "chars": len(txt), "simplified_chars": sorted({ch for ch in txt if ch in SIMP}), "text": txt[:3000]}
        except Exception as e: rec = {"rep": i, "error": repr(e)[:300]}
        out.append(rec); print("novel", i, rec.get("chars"), rec.get("tg_tps"), flush=True)
    ok = [x for x in out if "error" not in x]
    R["novel"] = {"runs": out, "median_chars": med([x["chars"] for x in ok]), "median_tg_tps": med([x["tg_tps"] for x in ok if x["tg_tps"]]),
                  "median_total_s": med([x["total_s"] for x in ok])}
    save()

for sec in A.only.split(","):
    t = time.time(); globals()[sec](); R.setdefault("section_s", {})[sec] = round(time.time() - t, 1); save()
R["finished"] = time.strftime("%Y-%m-%dT%H:%M:%S%z"); save(); print("CLIENT_DONE", flush=True)
