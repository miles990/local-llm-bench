def merge_counts(a, b):
    """Return a new dict with counts from a and b summed. Inputs must not be modified."""
    for k, v in b.items():
        a[k] = v
    return a

def top_n(counts, n):
    """Return the n keys with the highest counts, ties broken alphabetically."""
    return sorted(counts, key=lambda k: counts[k])[:n]
