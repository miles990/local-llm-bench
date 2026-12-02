import sys, io, contextlib, tempfile
sys.path.insert(0, sys.argv[1])
from ledger.parse import parse_line
from ledger.report import totals_by_category
from ledger import cli
r = parse_line("2026-12-01,food,-120.5,lunch, with Bob")
assert r == {"date":"2026-12-01","category":"food","amount":-120.5,"note":"lunch, with Bob"}, r
t = totals_by_category(["2026-12-01,food,-10,a", "", "2026-12-02,food,-5.5,b", "2026-11-30,rent,-100,c"])
assert abs(t["food"] + 15.5) < 1e-9 and t["rent"] == -100, t
f = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False)
f.write("2026-12-01,food,-10,a\n2026-12-02,bus,-2.25,b\n2026-11-30,food,-100,c\n2026-12-03,food,-0.333,x, y\n"); f.close()
buf = io.StringIO()
with contextlib.redirect_stdout(buf): cli.main([f.name, "--month", "2026-12"])
lines = [l for l in buf.getvalue().splitlines() if l.strip()]
assert lines == ["bus\t-2.25", "food\t-10.33"], lines
print("CHECK_PASSED")
