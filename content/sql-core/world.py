"""The world of the SQL subject: its tables, the sample rows of the lessons, and rows by chance.

A coding community (learners, problems, submissions, study sessions, events) and Semicolon, the café
next door (customers, products, orders and what belongs to them). Every name is made up. A problem
uses some of these tables, each with some of its columns, never others: a reader learns them once.
"""

from datetime import date, datetime, timedelta
from decimal import Decimal


def table(key, columns, nullable=(), refs=None):
    """`refs` says which table's `id` a column holds."""
    return {"key": key, "columns": columns, "nullable": set(nullable), "refs": refs or {}}


TABLES = {
    "learners": table(
        ["id"],
        {
            "id": "integer",
            "name": "text",
            "email": "text",
            "city": "text",
            "invited_by": "integer",
            "joined_on": "date",
        },
        nullable=["email", "city", "invited_by"],
        refs={"invited_by": "learners"},
    ),
    "problems": table(
        ["id"],
        {
            "id": "integer",
            "title": "text",
            "topic": "text",
            "difficulty": "text",
            "minutes": "integer",
        },
        nullable=["minutes"],
    ),
    "submissions": table(
        ["id"],
        {
            "id": "integer",
            "learner_id": "integer",
            "problem_id": "integer",
            "status": "text",
            "runtime_ms": "integer",
            "submitted_at": "timestamp",
        },
        nullable=["status", "runtime_ms"],
        refs={"learner_id": "learners", "problem_id": "problems"},
    ),
    "study_sessions": table(
        ["id"],
        {
            "id": "integer",
            "learner_id": "integer",
            "started_at": "timestamp",
            "ended_at": "timestamp",
        },
        nullable=["ended_at"],
        refs={"learner_id": "learners"},
    ),
    "events": table(
        ["id"],
        {"id": "integer", "learner_id": "integer", "name": "text", "happened_at": "timestamp"},
        refs={"learner_id": "learners"},
    ),
    "customers": table(
        ["id"],
        {"id": "integer", "name": "text", "email": "text", "city": "text"},
        nullable=["email", "city"],
    ),
    "products": table(
        ["id"],
        {
            "id": "integer",
            "name": "text",
            "category": "text",
            "price": "numeric(8,2)",
            "stock": "integer",
        },
        nullable=["price"],
    ),
    "product_parts": table(
        ["product_id", "part_id"],
        {"product_id": "integer", "part_id": "integer", "quantity": "integer"},
        refs={"product_id": "products", "part_id": "products"},
    ),
    "orders": table(
        ["id"],
        {
            "id": "integer",
            "customer_id": "integer",
            "channel": "text",
            "status": "text",
            "total": "numeric(10,2)",
            "refunded": "numeric(10,2)",
            "ordered_at": "timestamp",
        },
        nullable=["customer_id", "refunded"],
        refs={"customer_id": "customers"},
    ),
    "order_items": table(
        ["order_id", "product_id"],
        {
            "order_id": "integer",
            "product_id": "integer",
            "quantity": "integer",
            "unit_price": "numeric(8,2)",
        },
        refs={"order_id": "orders", "product_id": "products"},
    ),
    "payments": table(
        ["id"],
        {
            "id": "integer",
            "order_id": "integer",
            "amount": "numeric(10,2)",
            "paid_at": "timestamp",
        },
        refs={"order_id": "orders"},
    ),
    "card_movements": table(
        ["id"],
        {
            "id": "integer",
            "customer_id": "integer",
            "amount": "numeric(8,2)",
            "moved_at": "timestamp",
        },
        refs={"customer_id": "customers"},
    ),
    "bookings": table(
        ["id"],
        {
            "id": "integer",
            "room": "text",
            "customer_id": "integer",
            "starts_at": "timestamp",
            "ends_at": "timestamp",
        },
        refs={"customer_id": "customers"},
    ),
    "staff": table(
        ["id"],
        {
            "id": "integer",
            "name": "text",
            "role": "text",
            "manager_id": "integer",
            "hourly_wage": "numeric(6,2)",
        },
        nullable=["manager_id", "hourly_wage"],
        refs={"manager_id": "staff"},
    ),
}

# What the examples of the lessons run on. `sql-basics` shows it, so a change here is one there.
SAMPLE = {
    "learners": [
        [1, "Nour", "nour@mail.test", "Lisbon", None, "2026-01-05"],
        [2, "Ivo", "ivo@post.test", "Oslo", 1, "2026-01-12"],
        [3, "Mei", None, "Lisbon", 1, "2026-02-02"],
        [4, "Lena", "lena@mail.test", None, 2, "2026-02-14"],
        [5, "Otis", "otis@post.test", "Turin", None, "2026-03-01"],
        [6, "Ines", "ines@mail.test", "Oslo", 4, "2026-03-09"],
    ],
    "problems": [
        [1, "Two Bowls", "arrays", "easy", 10],
        [2, "Lost Keys", "hashing", "easy", 15],
        [3, "Train Yard", "graphs", "hard", 45],
        [4, "Night Shift", "graphs", "medium", 30],
        [5, "Paper Maze", "graphs", "hard", None],
    ],
    "submissions": [
        [1, 1, 1, "accepted", 40, "2026-03-02 09:00:00"],
        [2, 1, 2, "wrong answer", 55, "2026-03-03 09:10:00"],
        [3, 1, 2, "accepted", 52, "2026-03-03 09:20:00"],
        [4, 1, 3, "accepted", 210, "2026-03-04 20:00:00"],
        [5, 2, 1, "wrong answer", 90, "2026-03-02 18:00:00"],
        [6, 2, 1, "accepted", 61, "2026-03-05 18:30:00"],
        [7, 3, 1, "accepted", 35, "2026-03-03 12:00:00"],
        [8, 3, 4, "time limit", None, "2026-03-06 12:00:00"],
        [9, 1, 4, "accepted", 120, "2026-03-07 08:00:00"],
        [10, 2, 4, None, None, "2026-03-07 21:00:00"],
    ],
    "study_sessions": [
        [1, 1, "2026-03-02 08:50:00", "2026-03-02 09:30:00"],
        [2, 2, "2026-03-02 09:10:00", "2026-03-02 09:40:00"],
        [3, 3, "2026-03-02 09:20:00", "2026-03-02 10:00:00"],
        [4, 4, "2026-03-02 09:40:00", "2026-03-02 10:10:00"],
        [5, 2, "2026-03-03 18:00:00", None],
    ],
    "events": [
        [1, 1, "visited", "2026-03-02 10:00:00"],
        [2, 1, "signed_up", "2026-03-02 10:05:00"],
        [3, 1, "first_run", "2026-03-02 10:20:00"],
        [4, 1, "first_solve", "2026-03-02 11:30:00"],
        [5, 2, "visited", "2026-03-02 10:02:00"],
        [6, 2, "signed_up", "2026-03-02 10:40:00"],
        [7, 3, "visited", "2026-03-02 10:10:00"],
        [8, 3, "first_run", "2026-03-02 10:12:00"],
        [9, 4, "visited", "2026-03-02 12:00:00"],
    ],
    "customers": [
        [1, "Rosa", "rosa@mail.test", "Lisbon"],
        [2, "Bram", "bram@post.test", "Ghent"],
        [3, "Ilse", None, "Ghent"],
        [4, "Dario", "dario@mail.test", None],
        [5, "Rosa", "ROSA@mail.test", "Lisbon"],
    ],
    "products": [
        [1, "Espresso", "coffee", "2.20", 100],
        [2, "Flat White", "coffee", "3.80", 80],
        [3, "Croissant", "bakery", "2.50", 12],
        [4, "Rye Loaf", "bakery", "5.50", 0],
        [5, "Grid Notebook", "shop", "7.00", 25],
        [6, "Breakfast Box", "boxes", None, 5],
        [7, "Weekend Crate", "boxes", "21.00", 3],
    ],
    "product_parts": [[6, 1, 1], [6, 3, 2], [7, 6, 2], [7, 4, 1]],
    "orders": [
        [1, 1, "counter", "paid", "6.90", None, "2026-03-02 08:15:00"],
        [2, 2, "online", "paid", "14.00", None, "2026-03-02 10:00:00"],
        [3, None, "counter", "paid", "3.80", None, "2026-03-03 08:05:00"],
        [5, 1, "online", "refunded", "12.50", "5.50", "2026-03-03 19:00:00"],
        [6, 3, "counter", "cancelled", "2.20", None, "2026-03-05 09:00:00"],
        [9, 1, "counter", "paid", "8.80", None, "2026-03-06 08:20:00"],
    ],
    "order_items": [
        [1, 1, 2, "2.20"],
        [1, 3, 1, "2.50"],
        [2, 5, 2, "7.00"],
        [3, 2, 1, "3.80"],
        [5, 4, 1, "5.50"],
        [5, 5, 1, "7.00"],
        [6, 1, 1, "2.20"],
        [9, 2, 1, "3.80"],
        [9, 3, 2, "2.50"],
    ],
    "payments": [
        [1, 1, "6.90", "2026-03-02 08:15:00"],
        [2, 2, "14.00", "2026-03-02 10:01:00"],
        [3, 3, "3.80", "2026-03-03 08:05:00"],
        [4, 5, "12.50", "2026-03-03 19:00:00"],
        [5, 9, "5.00", "2026-03-06 08:20:00"],
        [6, 9, "3.80", "2026-03-06 08:21:00"],
    ],
    "card_movements": [
        [1, 1, "20.00", "2026-03-01 09:00:00"],
        [2, 1, "-6.90", "2026-03-02 08:15:00"],
        [3, 1, "-5.00", "2026-03-06 08:20:00"],
        [4, 2, "10.00", "2026-03-02 09:55:00"],
        [5, 2, "-4.00", "2026-03-02 10:01:00"],
    ],
    "bookings": [
        [1, "Loft", 1, "2026-03-02 10:00:00", "2026-03-02 12:00:00"],
        [2, "Loft", 2, "2026-03-02 11:00:00", "2026-03-02 13:00:00"],
        [3, "Loft", 3, "2026-03-02 13:00:00", "2026-03-02 14:00:00"],
        [4, "Quiet Room", 2, "2026-03-02 10:00:00", "2026-03-02 11:00:00"],
    ],
    "staff": [
        [1, "Greta", "manager", None, "24.00"],
        [2, "Pavel", "barista", 1, "15.00"],
        [3, "Suki", "barista", 1, "15.00"],
        [4, "Tomas", "baker", 1, "17.50"],
        [5, "Wren", "baker", 4, "18.00"],
        [6, "Yara", "barista", 2, None],
        [7, "Zeno", "barista", 2, "13.50"],
    ],
}

# ---- Rows by chance ----
# Each function gives whole rows; `only` keeps the columns a problem has.

NAMES = [
    "Abel", "Anouk", "Bram", "Celia", "Dario", "Edda", "Emil", "Farah", "Goran", "Hana", "Ilse",
    "Ines", "Ivo", "Jonas", "Kaia", "Lena", "Luca", "Mei", "Milo", "Nadia", "Nour", "Otis", "Petra",
    "Quinn", "Rosa", "Sami", "Suki", "Tomas", "Uma", "Vera", "Wren", "Yara", "Zeno",
]  # fmt: skip
CITIES = ["Ghent", "Lisbon", "Oslo", "Turin", "Porto", "Graz"]
TOPICS = ["arrays", "hashing", "graphs", "strings", "trees"]
DIFFICULTIES = ["easy", "medium", "hard"]
STATUSES = ["accepted", "accepted", "wrong answer", "time limit"]
CHANNELS = ["counter", "online", "phone"]
CATEGORIES = ["coffee", "bakery", "shop", "boxes"]
FIRST = ["Paper", "Night", "Lost", "Quiet", "Copper", "Winter", "Glass", "River", "Double", "Tiny"]
SECOND = ["Maze", "Shift", "Keys", "Yard", "Bowls", "Ladder", "Harbour", "Letters", "Clock", "Bridge"]
GOODS = ["Espresso", "Flat White", "Mocha", "Croissant", "Rye Loaf", "Scone", "Notebook", "Mug", "Pencil"]
KINDS = ["", "Large ", "Small ", "Oat ", "Blue ", "Iced "]

START = datetime(2026, 3, 2)


def only(name: str, rows: list, *columns: str) -> list:
    """The rows of a table with these columns only."""
    at = [list(TABLES[name]["columns"]).index(column) for column in columns]
    return [[row[i] for i in at] for row in rows]


def maybe(rng, value, chance=0.2):
    """`value`, or now and then NULL."""
    return None if rng.random() < chance else value


def ids(rng, count: int, step=3) -> list:
    """Growing ids with gaps between them."""
    found, last = [], 0
    for _ in range(count):
        last += rng.randint(1, step)
        found.append(last)
    return found


def moment(rng, days=14, start=START, minutes=1) -> str:
    """A time in the days after `start`, on a multiple of `minutes`."""
    whole = days * 24 * 60 // minutes
    return str(start + timedelta(minutes=rng.randrange(whole) * minutes))


def day(rng, days=90, start=date(2026, 1, 1)) -> str:
    return str(start + timedelta(days=rng.randrange(days)))


def money(rng, low=1, high=60) -> Decimal:
    """An amount on a multiple of ten cents, so equal ones do happen."""
    return Decimal(rng.randint(low * 10, high * 10)) / 10


def learners(rng, count, cities=CITIES, days=90) -> list:
    rows = []
    for i in ids(rng, count):
        name = rng.choice(NAMES)
        host = rng.choice(["mail.test", "post.test", "Mail.test", "uni.test"])
        invited = rng.choice(rows)[0] if rows and rng.random() < 0.6 else None
        email = maybe(rng, f"{name.lower()}{i}@{host}")
        rows.append([i, name, email, maybe(rng, rng.choice(cities)), invited, day(rng, days)])
    return rows


def problems(rng, count, topics=TOPICS) -> list:
    rows = []
    for i in ids(rng, count):
        title = f"{rng.choice(FIRST)} {rng.choice(SECOND)}"
        minutes = maybe(rng, rng.randrange(5, 65, 5), 0.15)
        rows.append([i, title, rng.choice(topics), rng.choice(DIFFICULTIES), minutes])
    return rows


def submissions(rng, who, what, count, days=14, minutes=1) -> list:
    """By the learners `who` on the problems `what`, both lists of ids."""
    rows = []
    for i in ids(rng, count) if who and what else []:
        status = maybe(rng, rng.choice(STATUSES), 0.1)
        runtime = rng.randrange(20, 400, 10) if status in ("accepted", "wrong answer") else None
        at = moment(rng, days, minutes=minutes)
        rows.append([i, rng.choice(who), rng.choice(what), status, runtime, at])
    return rows


def customers(rng, count) -> list:
    rows = []
    for i in ids(rng, count):
        name = rng.choice(NAMES)
        rows.append([i, name, maybe(rng, f"{name.lower()}@mail.test"), maybe(rng, rng.choice(CITIES))])
    return rows


def products(rng, count, categories=CATEGORIES, unpriced=0.1) -> list:
    rows = []
    for i in ids(rng, count):
        name = rng.choice(KINDS) + rng.choice(GOODS)
        price = maybe(rng, money(rng, 1, 15), unpriced)
        rows.append([i, name, rng.choice(categories), price, rng.choice([0, 3, 12, 40])])
    return rows


def orders(rng, who, count, days=14, walk_in=0.2) -> list:
    """By the customers `who`, a list of ids; now and then by nobody known."""
    rows = []
    for i in ids(rng, count):
        customer = maybe(rng, rng.choice(who), walk_in) if who else None
        status = rng.choice(["paid", "paid", "paid", "cancelled", "refunded"])
        total = money(rng)
        back = rng.choice([total, total / 2]) if status == "refunded" else None
        rows.append([i, customer, rng.choice(CHANNELS), status, total, back, moment(rng, days)])
    return rows


def order_items(rng, which, what, most=4) -> list:
    """The items of the orders `which`, of the products `what`, both lists of ids."""
    rows = []
    for order in which if what else []:
        for product in rng.sample(what, rng.randint(1, min(most, len(what)))):
            rows.append([order, product, rng.randint(1, 5), money(rng, 1, 15)])
    return rows


def staff(rng, count, unpaid=0.1) -> list:
    rows = []
    for i in ids(rng, count):
        boss = rng.choice(rows)[0] if rows and rng.random() < 0.9 else None
        wage = maybe(rng, Decimal(rng.randint(24, 44)) / 2, unpaid)
        rows.append([i, rng.choice(NAMES), rng.choice(["barista", "baker", "clerk"]), boss, wage])
    return rows


def first(rows: list) -> list:
    """The ids of some rows."""
    return [row[0] for row in rows]
