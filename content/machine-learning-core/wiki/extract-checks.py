"""The checks on Halden Print's invoice H-2291 that need no model, and what each can and can't catch."""

from visuals import column, records, still

LINES = [(250, 0.90), (2, 60.00), (1, 67.50)]
NET = round(sum(q * u for q, u in LINES), 2)
TAX = round(0.20 * NET, 2)
assert (NET, TAX, NET + TAX) == (412.50, 82.50, 495.00)


def real(day, month, year):
    days = [31, 29 if year % 4 == 0 and (year % 100 or year % 400 == 0) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    return 1 <= month <= 12 and 1 <= day <= days[month - 1]


assert not real(31, 11, 2026) and real(30, 11, 2026)


def iban_ok(iban):
    """The two check digits of an IBAN: moved to the end, letters as numbers, the whole is 1 modulo 97."""
    s = iban[4:] + iban[:4]
    return int("".join(str(int(c, 36)) for c in s)) % 97 == 1


assert iban_ok("GB82WEST12345698765432") and not iban_ok("GB82WEST12345698765423")  # the standard's example, and two digits swapped

still(
    "H-2291: the sums close, the account is on file; 31.11 is no real date, so it goes to a person.",
    column(
        records(
            ["check", "H-2291"],
            [
                ["lines = net", "€412.50 ✓"],
                ["net + tax = total", "€495.00 ✓"],
                ["date is real", "31.11 ✗"],
                ["VAT number digits", "✓"],
                ["account on file", "✓"],
                ["two readings agree", "11 of 12"],
            ],
            focus="H-2291",
            now=2,
        ),
        title="Checks without a model",
    ),
)
