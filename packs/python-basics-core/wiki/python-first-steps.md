+++
title = "First steps"
topics = ["First steps"]
overview = "Names, numbers, and giving an answer back"
problems = ["rectangle-area", "last-digit"]
+++

A program is a list of instructions. Python reads them from top to bottom, one line at a time.

## Where you type

Each exercise gives you a start like this one:

```python
class Solution:
    def double(self, n: int) -> int:
        # Write your code here.
        pass
```

- **Leave the `class` and `def` lines as they are.** Later lessons explain them.
- `n` is the value you are given. `int` says that it is a whole number.
- `pass` does nothing. Put your own lines in its place, just as far to the right.
- `return` gives your answer back, and ends the work.
- Python skips everything after a `#`. It is a note for people.

So the whole answer here is one line:

```python
class Solution:
    def double(self, n: int) -> int:
        return n * 2
```

**Run** tries your code on the examples. **Submit** tries it on every test case.

## Give a value a name

```python example
price = 4
count = 3
total = price * count
total               # 12
total = total + 1
total               # 13: a name can get a new value
```

`=` means "store this under that name". Python works out the right side first, then stores it. A name like
this is called a **variable**.

## Numbers

```python example
7 + 2     # 9
7 - 2     # 5
7 * 2     # 14
7 / 2     # 3.5
7 // 2    # 3: divided, then rounded down
7 % 2     # 1: what is left over
7 ** 2    # 49: 7 times 7
```

A whole number is an `int`, and one with a decimal point is a `float`. `/` always gives a `float`, even for
`6 / 2`, which is `3.0`.

## Look inside with print

```python example
total = 12
print("The total is", total)    # The total is 12
```

`print` shows a value under your result, so that you can see what your code is doing. It is not your answer:
only `return` gives that.

## When it goes wrong

Everybody gets errors. Read the **last line** first: it says what happened. The line number above it says
where.

- `SyntaxError`: Python cannot read the line. Look for a missing bracket, quote or colon.
- `IndentationError`: a line starts too far to the left or to the right.
- `NameError`: a name Python does not know. It is often a typo.
- `TypeError`: two things that do not go together, such as a number plus a text.

## Common mistakes

- `print` in the place of `return`. The answer is then `None`, which means "nothing". The result shows it as
  `null`.
- `Total` and `total` are two different names.
- Lines that belong together start at the same place. Use four spaces: the Tab key types them.
