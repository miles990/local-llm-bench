#!/usr/bin/env python3
import json, os, statistics, sys, glob, subprocess
ID, MODEL, VARIANT, QUANT, ENG, MPATH, XARGS, LOAD, REPS = sys.argv[1:10]
o = f"results/raw/{ID}"; home = os.path.expanduser("~")
def j(p):
    try: return json.load(open(p))
    except Exception: return None
def ver():
    try:
        if ENG == "llama": return subprocess.run(["/opt/homebrew/bin/llama-server", "--version"], capture_output=True, text=True).stderr.strip().splitlines()[0]
        if ENG == "prism": return subprocess.run([home + "/opt/llama-prism/llama-server", "--version"], capture_output=True, text=True).stderr.strip().splitlines()[0]
        if ENG == "splash": return subprocess.run(["splash", "--version"], capture_output=True, text=True).stdout.strip()
        if ENG == "mlx": return subprocess.run([home + "/opt/mlx-venv/bin/python", "-c", "import mlx_lm,mlx.core as m;print('mlx-lm',mlx_lm.__version__,'mlx',m.__version__)"], capture_output=True, text=True).stdout.strip()
    except Exception as e: return repr(e)
pis = {t: [x for x in (j(p) for p in sorted(glob.glob(f"{o}.pi-{t}.*.json"))) if x] for t in ("easy", "multi")}
med = lambda xs: round(statistics.median(xs), 1) if xs else None
D = {"id": ID, "model": MODEL, "variant": VARIANT, "quant": QUANT, "engine": ENG, "engine_version": ver(), "model_path": MPATH,
     "server_extra_args": XARGS.replace(home, "~"), "load_s": float(LOAD), "reps": int(REPS),
     "client": j(o + ".client.json"), "mem": j(o + ".mem.json"),
     "pi": {t: {"runs": v, "passed": f'{sum(x["passed"] for x in v)}/{len(v)}', "median_wall_s": med([x["wall_s"] for x in v])} for t, v in pis.items()}}
s = json.dumps(D, indent=1, ensure_ascii=False).replace(home, "~")
open(o + ".json", "w").write(s)
for p in glob.glob(o + ".pi-*.json") + [o + ".client.json", o + ".mem.json"]:
    if os.path.exists(p): os.remove(p)
print("merged", o + ".json")
