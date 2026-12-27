"""The small model scored two ways: on invoices drawn at random, whose suppliers it trained on, and on suppliers kept
aside; and where its errors on the kept-aside suppliers fall. The results are assumptions."""

from visuals import column, records, still

RANDOM, BY_SUPPLIER, LARGE = 99.3, 96.8, 98.9  # fields right in 100
TOP3 = 40  # in 100 of the errors on kept-aside suppliers come from 3 of them
assert RANDOM > LARGE > BY_SUPPLIER

still(
    "Assumed: the small model gets 99.3 fields in 100 on suppliers it knows and 96.8 on new ones.",
    column(
        records(
            ["test split", "small", "large"],
            [["at random", f"{RANDOM}%", f"{LARGE}%"], ["by supplier", f"{BY_SUPPLIER}%", f"{LARGE}%"]],
            focus="small",
            now=1,
        ),
        title="Fields right",
    ),
    column(
        records(["errors, by supplier", "in 100"], [["3 layouts", TOP3], ["the other 297", 100 - TOP3]]),
        title="300 kept aside",
    ),
)
