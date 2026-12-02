from sol import parse_duration
assert parse_duration("1h30m") == 5400
assert parse_duration("45s") == 45
assert parse_duration("2h") == 7200
assert parse_duration("1h2m3s") == 3723
assert parse_duration("90m") == 5400
assert parse_duration("  10s ") == 10
for bad in ["", "abc", "1x", "3m2h", "1.5h", "h"]:
    try:
        parse_duration(bad)
    except ValueError:
        pass
    else:
        raise AssertionError("no ValueError for %r" % bad)
print("ALL_TESTS_PASSED")
