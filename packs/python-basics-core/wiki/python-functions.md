+++
title = "Functions"
topics = ["Functions"]
overview = "Give a piece of work a name"
problems = ["sum-of-squares", "tidy-the-names"]
+++

A **function** is a piece of code with a name. You write it once, and use it as often as you like.

## Write one, then call it

```python example
def area(width: int, height: int) -> int:
    return width * height


area(3, 4)              # 12
area(2, 5) + area(1, 1) # 11
```

- `def` starts it, then come its name and, between brackets, what it needs: its **parameters**.
- `area(3, 4)` **calls** it: `width` is 3 and `height` is 4 while it runs.
- The call stands for what `return` gives back, so you can use it in a sum.
- `: int` and `-> int` tell the reader the types. Python runs without them too.

## No return, no answer

A function that never reaches a `return` gives back `None`, Python's word for "nothing".

```python example
def shout(word: str) -> None:
    word = word.upper()    # and then nothing is returned


shout("hi") is None    # True
```

## A default value

```python example
def greet(name: str, word: str = "Hello") -> str:
    return f"{word}, {name}"


greet("Ada")          # "Hello, Ada"
greet("Ada", "Bye")   # "Bye, Ada"
```

## What happens inside stays inside

A name made in a function is gone when the function ends. Values go in through the parameters, and come out
through `return`.

```python example
total = 1


def add(a: int, b: int) -> int:
    total = a + b    # another total, only in here
    return total


add(2, 3)    # 5
total        # 1
```

## In an exercise

Put a function of your own **above** `class Solution`, and call it from the method:

```python example
def is_even(n: int) -> bool:
    return n % 2 == 0


class Solution:
    def count_even(self, nums: list[int]) -> int:
        count = 0
        for n in nums:
            if is_even(n):
                count += 1
        return count


Solution().count_even([4, 7, 10])    # 2
```

Small functions with good names are easier to read, and to get right one at a time.

## Common mistakes

- `area` without brackets is the function itself. `area(3, 4)` runs it.
- Calling a function and not using the result: write `x = area(3, 4)`, or return it.
