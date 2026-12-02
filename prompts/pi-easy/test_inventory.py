from inventory import merge_counts, top_n
a = {"apple": 2, "pear": 1}; b = {"apple": 3, "fig": 4}
m = merge_counts(a, b)
assert m == {"apple": 5, "pear": 1, "fig": 4}, m
assert a == {"apple": 2, "pear": 1}, "input a was modified"
assert top_n({"x": 3, "y": 5, "z": 5, "w": 1}, 2) == ["y", "z"]
assert top_n({"b": 1, "a": 1}, 2) == ["a", "b"]
print("ALL_TESTS_PASSED")
