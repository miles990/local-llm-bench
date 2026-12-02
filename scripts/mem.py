#!/usr/bin/env python3
"""mem.py <server_pid> <out.json>: sample memory every second until SIGTERM.
free_pct = kern.memorystatus_level (same number as memory_pressure's 'free percentage').
wired_gb = vm_stat 'Pages wired down' (Metal buffers are wired). rss_gb = RSS of the server process tree.
other_llm_gb = RSS of other llama-server / splash processes (to catch the router reloading a model mid-run)."""
import json, signal, subprocess, sys, time
pid, out = int(sys.argv[1]), sys.argv[2]
PAGE = int(subprocess.check_output(["sysctl", "-n", "hw.pagesize"]))
S = []; marks = {}
def sample():
    lvl = int(subprocess.check_output(["sysctl", "-n", "kern.memorystatus_level"]))
    vm = subprocess.check_output(["vm_stat"], text=True)
    wired = next(int(l.split(":")[1].strip(" .")) for l in vm.splitlines() if l.startswith("Pages wired down")) * PAGE / 1e9
    ps = subprocess.check_output(["ps", "-A", "-o", "pid=,ppid=,rss=,comm="], text=True).splitlines()
    rows = [l.split(None, 3) for l in ps]; kids = {pid}; changed = True
    while changed:
        changed = False
        for r in rows:
            if int(r[1]) in kids and int(r[0]) not in kids: kids.add(int(r[0])); changed = True
    rss = sum(int(r[2]) for r in rows if int(r[0]) in kids) * 1024 / 1e9
    other = sum(int(r[2]) for r in rows if int(r[0]) not in kids and any(k in r[3] for k in ("llama-server", "splash", "mlx_lm"))) * 1024 / 1e9
    return {"t": round(time.time(), 1), "free_pct": lvl, "wired_gb": round(wired, 2), "rss_gb": round(rss, 2), "other_llm_gb": round(other, 2)}
def dump(*_):
    base = S[0] if S else {}
    res = {"samples": len(S), "baseline": base, "marks": marks,
           "min_free_pct": min((s["free_pct"] for s in S), default=None),
           "peak_wired_gb": max((s["wired_gb"] for s in S), default=None),
           "peak_wired_delta_gb": round(max((s["wired_gb"] for s in S), default=0) - base.get("wired_gb", 0), 2),
           "peak_rss_gb": max((s["rss_gb"] for s in S), default=None),
           "max_other_llm_gb": max((s["other_llm_gb"] for s in S), default=None), "series": S[::5]}
    json.dump(res, open(out, "w"), indent=1); sys.exit(0)
def mark(*_):
    marks[f"mark{len(marks)}"] = sample()
signal.signal(signal.SIGTERM, dump); signal.signal(signal.SIGUSR1, mark)
while True:
    try: S.append(sample())
    except Exception: pass
    time.sleep(1)
