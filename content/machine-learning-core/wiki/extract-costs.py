"""What filling a field costs against sending it to a person, for a field with a chance p of being right. Assumed:
€20 for a wrong field booked, €0.10 for a person's 10 seconds."""

from visuals import column, line, plot, point, still

WRONG, LOOK = 20, 0.10
FROM = 1 - LOOK / WRONG  # 20(1 − p) = 0.10
assert round(FROM, 3) == 0.995


def picture(low):
    return plot(
        ("chance right p", low, 1),
        ("cost (€)", 0, 0.5 if low > 0.9 else 2),
        points=[point(FROM, LOOK, label="0.995", mark="now")] if low > 0.9 else [],
        lines=[line([(1, 0), (low, round(WRONG * (1 - low), 3))], name="fill"), line([(1, LOOK), (low, LOOK)], name="a person")],
    )


still(
    "Assumed €20 a wrong field, €0.10 a look: filling costs less than a person from p = 0.995 up.",
    column(picture(0.9), title="Chance 0.90 to 1 (€0 to 2)"),
    column(picture(0.98), title="Zoom: 0.98 to 1 (€0 to 0.50)"),
)
