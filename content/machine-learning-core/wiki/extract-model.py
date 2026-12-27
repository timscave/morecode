"""Three ways to read Tallyford's invoices, on 2,000 checked invoices of suppliers that none of them saw before. The
results are assumptions."""

from visuals import column, records, still

FIELDS = 12
ROWS = [("templates", "none", "€0"), ("large model", "98.9%", "€16.50"), ("small model", "96.8%", "€1.50")]
assert round(100 * 0.989**FIELDS, 1) == 87.6  # invoices with every field right, if fields were wrong independently

still(
    "New suppliers, assumed: templates read none, the large model 98.9 fields in 100, the small 96.8.",
    column(
        records(["new suppliers", "fields", "per 1,000"], [list(r) for r in ROWS], focus="fields", now=1),
        title="2,000 checked invoices",
        note="Cost a 1,000 invoices at assumed prices; the small one runs on Tallyford's own machines.",
    ),
)
