from .parse import parse_line

def totals_by_category(lines):
    out = {}
    for ln in lines:
        if not ln.strip():
            continue
        r = parse_line(ln)
        out[r["category"]] = r["amount"]
    return out
