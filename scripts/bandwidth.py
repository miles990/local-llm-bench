#!/usr/bin/env python3
"""bandwidth.py: measured GPU memory bandwidth with MLX (read+write of a 2 GiB buffer, median of 10). Run with nothing else loaded."""
import json, statistics, time, mlx.core as mx
n = 2 * 1024**3 // 4; a = mx.ones((n,), dtype=mx.float32); mx.eval(a)
ts = []
for _ in range(12):
    t = time.perf_counter(); b = a * 1.0001; mx.eval(b); ts.append(time.perf_counter() - t); del b
ts = ts[2:]; gbps = 2 * n * 4 / statistics.median(ts) / 1e9
info = mx.device_info() if hasattr(mx, "device_info") else mx.metal.device_info()
print(json.dumps({"copy_gbps_median": round(gbps, 1), "device": info}, indent=1))
