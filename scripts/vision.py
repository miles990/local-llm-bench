#!/usr/bin/env python3
"""vision.py --base http://127.0.0.1:8899/v1 --out <json> [--reps 3] [--nothink '{json extras}']
Sends each question in prompts/vision/vision.json with its image (base64 data URL) to an OpenAI-compatible server,
streams the answer, grades it against the gold answer, records accuracy, time to first token and generation speed."""
import argparse, base64, json, os, re, statistics, time, unicodedata, urllib.request, uuid
ap = argparse.ArgumentParser(); ap.add_argument("--base", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--reps", type=int, default=3); ap.add_argument("--nothink", default="{}"); ap.add_argument("--max-tokens", type=int, default=1500)
A = ap.parse_args(); NOTHINK = json.loads(A.nothink)
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "prompts", "vision"); V = json.load(open(os.path.join(D, "vision.json")))
med = lambda xs: round(statistics.median(xs), 2) if xs else None
norm = lambda s: re.sub(r"\s+", "", unicodedata.normalize("NFKC", s)).lower()
def hit(alt, t): return bool(re.search(alt[3:], t)) if alt.startswith("re:") else norm(alt) in t
def grade(q, text):
    t = norm(text)
    return all(any(hit(a, t) for a in g) for g in q["match"]) and not any(norm(n) in t for n in q.get("not", []))
def ask(q):
    mime = "image/jpeg" if q["image"].endswith(".jpg") else "image/png"
    url = f"data:{mime};base64," + base64.b64encode(open(os.path.join(D, q["image"]), "rb").read()).decode()
    # the system prompt starts with a random id: no prompt-cache hits, so TTFT includes reading the image
    body = {"model": "default_model", "max_tokens": A.max_tokens, "temperature": 0.6, "top_p": 0.95, "top_k": 20, "stream": True,
            "stream_options": {"include_usage": True}, **NOTHINK,
            "messages": [{"role": "system", "content": f"[{uuid.uuid4().hex[:8]}] " + V["system"]},
                         {"role": "user", "content": [{"type": "image_url", "image_url": {"url": url}}, {"type": "text", "text": q["question"]}]}]}
    req = urllib.request.Request(A.base + "/chat/completions", data=json.dumps(body).encode(), headers={"Content-Type": "application/json", **({"Authorization": "Bearer " + os.environ["BENCH_API_KEY"]} if os.environ.get("BENCH_API_KEY") else {})})
    t0 = time.time(); r = urllib.request.urlopen(req, timeout=900)
    first = firstc = last = None; text = think = ""; usage = None; chunks = 0
    for raw in r:
        line = raw.decode("utf-8", "ignore").strip()
        if not line.startswith("data:") or "[DONE]" in line: continue
        d = json.loads(line[5:]); usage = d.get("usage") or usage
        for ch in d.get("choices") or []:
            dl = ch.get("delta") or {}; rc = dl.get("reasoning_content") or dl.get("reasoning") or ""; c = dl.get("content") or ""
            if rc or c:
                now = time.time(); chunks += 1; last = now; first = first or now
                if c and not firstc: firstc = now
                text += c; think += rc
    n = (usage or {}).get("completion_tokens") or chunks
    return {"ttft_s": round(first - t0, 2) if first else None, "ttfc_s": round(firstc - t0, 2) if firstc else None, "total_s": round(time.time() - t0, 2),
            "tg_tps": round((n - 1) / (last - first), 2) if first and last and last > first and n > 1 else None, "completion_tokens": n,
            "prompt_tokens": (usage or {}).get("prompt_tokens"), "think_chars": len(think), "text": text.strip()[:300]}
runs = []
for rep in range(A.reps):
    for q in V["questions"]:
        try:
            s = ask(q); s["correct"] = grade(q, s["text"])
        except Exception as e: s = {"error": repr(e)[:300], "correct": False}
        s.update(rep=rep, id=q["id"], category=q["category"], gold=q["gold"]); runs.append(s)
        print(rep, q["id"], s.get("correct"), s.get("ttft_s"), s.get("tg_tps"), (s.get("text") or s.get("error", ""))[:50].replace("\n", " "), flush=True)
cats = {}
for c in sorted({r["category"] for r in runs}):
    rs = [r for r in runs if r["category"] == c]; cats[c] = {"correct": sum(r["correct"] for r in rs), "n": len(rs)}
ok = [r for r in runs if "error" not in r]
res = {"reps": A.reps, "nothink_extra": NOTHINK, "correct": sum(r["correct"] for r in runs), "n": len(runs), "by_category": cats,
       "median_ttft_s": med([r["ttft_s"] for r in ok if r["ttft_s"]]), "median_ttfc_s": med([r["ttfc_s"] for r in ok if r["ttfc_s"]]),
       "median_total_s": med([r["total_s"] for r in ok]), "median_tg_tps": med([r["tg_tps"] for r in ok if r["tg_tps"]]), "runs": runs}
json.dump(res, open(A.out, "w"), indent=1, ensure_ascii=False)
print("ACCURACY", res["correct"], "/", res["n"], cats, "ttft", res["median_ttft_s"], "tg", res["median_tg_tps"])
