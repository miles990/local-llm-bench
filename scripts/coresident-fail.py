import json, os, sys
s, fail, tail, ids = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]; o = f"results/raw/coresident/{s}"
m = json.load(open(o + ".mem.json")) if os.path.exists(o + ".mem.json") else None
json.dump({"set": s, "combos": ids, "failed": fail, "log_tail": tail.replace(os.path.expanduser("~"), "~"), "mem": m}, open(o + ".json", "w"), indent=1, ensure_ascii=False)
if os.path.exists(o + ".mem.json"): os.remove(o + ".mem.json")
print("recorded failure", fail)
