import sys
from .report import totals_by_category

def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    lines = open(argv[0]).read().splitlines()
    for cat, amt in totals_by_category(lines).items():
        print(f"{cat}\t{amt}")
