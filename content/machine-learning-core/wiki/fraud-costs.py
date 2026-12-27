"""What each answer costs for a payment with a chance p of fraud, in euros, and where the cheapest one changes. The
costs are assumed: €100 a fraud accepted, €20 a good payer refused, and a question that loses 1 good payer in 10 and
lets 1 fraudster in 10 through."""

from visuals import column, line, plot, point, still

MISS, TURNED_AWAY, ASK_GOOD, ASK_FRAUD = 100, 20, 2, 10


def accept(p):
    return MISS * p


def question(p):
    return ASK_FRAUD * p + ASK_GOOD * (1 - p)


def refuse(p):
    return TURNED_AWAY * (1 - p)


ASK_FROM, REFUSE_FROM, ALONE = 2 / 92, 18 / 28, 20 / 120
assert abs(accept(ASK_FROM) - question(ASK_FROM)) < 1e-12 and abs(question(REFUSE_FROM) - refuse(REFUSE_FROM)) < 1e-12
assert abs(accept(ALONE) - refuse(ALONE)) < 1e-12  # with no question, refuse from 1 in 6
assert (round(100 * ASK_FROM, 1), round(100 * REFUSE_FROM), round(100 * ALONE, 1)) == (2.2, 64, 16.7)
assert (round(accept(ASK_FROM), 2), round(question(REFUSE_FROM), 2)) == (2.17, 7.14)


def costs(top, upto, points):
    """The three costs against the chance in %, from 0 to `upto`."""
    return plot(
        ("chance of fraud (%)", 0, upto),
        ("cost (€)", 0, top),
        points=points,
        lines=[line(lambda x, f=f: round(f(x / 100), 3), name=name) for f, name in ((accept, "accept"), (question, "question"), (refuse, "refuse"))],
    )


still(
    "Accept under p = 2.2 in 100, question up to 64, then refuse. With no question, refuse from 16.7.",
    column(costs(25, 100, [point(round(100 * REFUSE_FROM, 1), round(question(REFUSE_FROM), 2), label="64", mark="now")]), title="Chance 0 to 100%"),
    column(costs(10, 10, [point(round(100 * ASK_FROM, 2), round(accept(ASK_FROM), 2), label="2.2", mark="now")]), title="Zoom: chance 0 to 10%"),
)
