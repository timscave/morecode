"""The share of invoices with every field right, against the number of fields, when each field is right 99 or 99.9
times in 100 and fields are wrong independently of each other."""

from visuals import column, line, plot, point, still

N, WITH_LINES = 12, 21  # 12 fields, and with 3 lines of 3 values each
assert (round(100 * 0.99**N, 1), round(100 * 0.999**N, 1), round(100 * 0.99**WITH_LINES, 1)) == (88.6, 98.8, 81.0)

still(
    "99 in 100 a field: 12 make 88.6 invoices in 100 fully right, 21 make 81.0; at 99.9, 98.8.",
    column(
        plot(
            ("fields an invoice", 1, 30),
            ("all right (%)", 70, 100),
            points=[point(N, round(100 * 0.99**N, 1), label="88.6", mark="now"), point(N, round(100 * 0.999**N, 1), label="98.8"), point(WITH_LINES, round(100 * 0.99**WITH_LINES, 1), label="81.0")],
            lines=[line(lambda n: round(100 * 0.99**n, 3), name="0.99"), line(lambda n: round(100 * 0.999**n, 3), name="0.999")],
        ),
        title="Invoices with every field right",
    ),
)
