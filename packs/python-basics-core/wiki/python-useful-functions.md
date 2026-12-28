+++
title = "Useful functions"
topics = ["Useful functions"]
overview = "What Python can do for you already"
problems = ["top-three-scores", "reverse-the-words", "hypotenuse"]
+++

Python comes with many functions, so look before you write one. These are the ones you will need most.

## Numbers in a list

```python example
nums = [5, 2, 9]
sum(nums)                      # 16
min(nums)                      # 2
max(nums)                      # 9
max(3, 8)                      # 8
sorted(nums)                   # [2, 5, 9]
sorted(nums, reverse=True)     # [9, 5, 2]
nums                           # [5, 2, 9]: still as it was
abs(-4)                        # 4
round(2.718, 1)                # 2.7
```

`sorted` gives a new list. `nums.sort()` sorts the list itself, and gives back `None`.

## Better loops

`enumerate` gives the position with each item. `zip` goes over two lists side by side.

```python example
places = []
for i, name in enumerate(["Ada", "Bo"]):
    places.append(f"{i}: {name}")

places    # ["0: Ada", "1: Bo"]

pairs = []
for name, age in zip(["Ada", "Bo"], [36, 41]):
    pairs.append(f"{name} is {age}")

pairs     # ["Ada is 36", "Bo is 41"]
```

## Strings to lists, and back

```python example
"one two three".split()      # ["one", "two", "three"]
"a,b,c".split(",")           # ["a", "b", "c"]
"-".join(["a", "b", "c"])    # "a-b-c"
list("abc")                  # ["a", "b", "c"]
```

## A list in one line

A **list comprehension** is a short loop that builds a list. Read it from the `for`.

```python example
nums = [1, 2, 3, 4]
[n * n for n in nums]                  # [1, 4, 9, 16]
[n for n in nums if n % 2 == 0]        # [2, 4]: only the even ones
```

An ordinary loop with `append` does the same. Use the one you find easier to read.

## Libraries

More functions are in libraries. `import` one at the top of your code, above the class.

```python example
import math

math.sqrt(16)      # 4.0: the square root
math.ceil(2.1)     # 3: rounded up
math.gcd(12, 18)   # 6: the largest number that divides both
```

### Counter

You can also import one name from a library. `Counter` does the counting of the last lesson for you:

```python example
from collections import Counter

counts = Counter("banana")
counts["a"]              # 3
counts["z"]              # 0: not an error
counts.most_common(1)    # [("a", 3)]
```

[Python for interviews](wiki:python-for-interviews) has more of them, for when you start on the harder
problems.

## Common mistakes

- `nums = nums.sort()` leaves you with `None`. Use `nums.sort()` alone, or `sorted(nums)`.
- Do not name a variable `sum`, `max` or `list`: you can no longer use the function.
- `min([])` is a `ValueError`: an empty list has no smallest number.
