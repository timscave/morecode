"""What each model costs to train and for each prediction, for n rows and d columns, with Potlark's numbers."""

from visuals import column, records, still

N, D = 200_000, 50  # Potlark's subscribers, and the columns of each row
SUPPORTS = 20_000  # assumed: the support vectors of a kernel SVM, a tenth of the rows

assert N * D == 10_000_000  # numbers the nearest-neighbors model keeps, and the products of one prediction
assert SUPPORTS * D == 1_000_000  # the products of one prediction of the kernel SVM
assert D + 1 == 51  # the numbers a linear model keeps: d weights and a bias

still(
    "n is the number of rows, d the columns. At Potlark n = 200,000 and d = 50: a nearest-neighbors prediction takes 10 million products; a linear one, 50.",
    column(
        records(["model", "work"], [["nearest", "none: keeps the rows"], ["linear SVM", "almost linear in n"], ["kernel SVM", "d × n² to d × n³"]]),
        title="Training",
        note="The kernel SVM of scikit-learn's SVC.",
    ),
    column(
        records(["model", "work"], [["nearest", "n × d = 10 million"], ["linear SVM", "d = 50"], ["kernel SVM", "s × d, s ≤ n"]]),
        title="Each prediction",
        note="s support vectors: 20,000 (assumed) is 1 million.",
    ),
)
