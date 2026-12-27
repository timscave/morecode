"""Tests of build_sql.py that need no Postgres.

runtime/python/bin/python3 -I -B scripts/content/test_build_sql.py
"""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_sql

PAGE = """+++
title = "A page"
+++

![A picture](visuals/a.json)

```sql example
SELECT 1 AS n;
```

The text after the first example.

```sql example
SELECT 1 AS n;
```

## Common mistakes

- The last line.
"""


def answer(*rows, columns=("a", "b")):
    return {"columns": list(columns), "rows": [list(row) for row in rows]}


class Lessons(unittest.TestCase):
    def build(self, text):
        with tempfile.TemporaryDirectory() as name:
            page = Path(name) / "wiki/a-page.md"
            page.parent.mkdir()
            page.write_text(text, encoding="utf-8")
            found = [{"columns": ["n"], "rows": [[1]]}]
            with (
                mock.patch.object(build_sql, "PACK", Path(name)),
                mock.patch.object(build_sql, "sample", lambda: ([], [])),
                mock.patch.object(build_sql, "run", lambda *_: found),
            ):
                files, errors = build_sql.lesson("a-page")
        self.assertEqual(errors, [])
        return files[page]

    def test_a_result_is_written_under_each_example(self):
        self.assertEqual(self.build(PAGE).count("```\n\n| n |\n|---|\n| 1 |\n\n"), 2)

    def test_a_second_build_changes_nothing(self):
        once = self.build(PAGE)
        self.assertEqual(self.build(once), once)
        self.assertTrue(once.endswith("- The last line.\n"))

    def test_an_old_result_is_replaced(self):
        once = self.build(PAGE)
        self.assertEqual(self.build(once.replace("| 1 |", "| 2 |\n| 3 |")), once)


class Answers(unittest.TestCase):
    def test_order_counts_only_when_asked(self):
        one, other = answer((1, "x"), (2, "y")), answer((2, "y"), (1, "x"))
        self.assertTrue(build_sql.same(one, other, ordered=False))
        self.assertFalse(build_sql.same(one, other, ordered=True))

    def test_repeated_rows_count(self):
        self.assertFalse(
            build_sql.same(answer((1, 1), (1, 1), (2, 2)), answer((1, 1), (2, 2), (2, 2)), False)
        )

    def test_columns_go_by_name(self):
        self.assertTrue(
            build_sql.same(answer((1, 2)), answer((2, 1), columns=("b", "a")), ordered=True)
        )
        self.assertFalse(build_sql.same(answer((1, 2)), answer((1, 2), columns=("a", "c")), True))

    def test_numbers_go_by_value_and_null_is_no_text(self):
        self.assertTrue(build_sql.same(answer(("2.50", 1)), answer(("2.5", "1.0")), ordered=True))
        self.assertFalse(build_sql.same(answer((None, 1)), answer(("", 1)), ordered=True))

    def test_the_order_a_statement_asks_for_may_go_over_a_line(self):
        self.assertTrue(build_sql.ORDER.search("Order the\nrows by `id`."))
        self.assertFalse(build_sql.ORDER.search("the total of an order"))


if __name__ == "__main__":
    unittest.main()
