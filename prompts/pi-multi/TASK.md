Fix and extend the `ledger` package:
1. `parse_line` must accept float amounts and notes that contain commas.
2. `totals_by_category` must sum amounts per category (currently it overwrites).
3. Add a `--month YYYY-MM` option to `ledger/cli.py` `main()` that only counts lines whose date starts with that month.
   Usage: `python3 -m ledger.cli FILE [--month YYYY-MM]`. Output lines are `category<TAB>total` sorted by category, totals rounded to 2 decimals.
Write your own quick test to confirm, then stop.
