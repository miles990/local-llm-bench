def parse_line(line):
    """'2026-12-01,food,-120.5,lunch' -> dict(date, category, amount(float), note). Note may contain commas."""
    date, cat, amount, note = line.strip().split(",")
    return {"date": date, "category": cat, "amount": int(amount), "note": note}
