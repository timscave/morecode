+++
title = "Conditions"
topics = ["Conditions"]
overview = "Do one thing or another"
problems = ["even-or-odd", "letter-grade", "leap-year"]
+++

An `if` runs its lines only when a test is true.

## if, elif, else

```python example
temperature = 12

if temperature < 0:
    advice = "Stay in"
elif temperature < 15:
    advice = "Take a coat"
else:
    advice = "No coat"

advice    # "Take a coat"
```

- Each test ends with a **colon**, and the lines that belong to it are four spaces in.
- Python goes from top to bottom, takes the **first** test that is true, and skips the rest.
- `elif` is short for "else if". You can have many of them, or none.
- `else` runs when no test was true. You can leave it out.

## Tests

A test gives `True` or `False`. These two are values as well, of the type `bool`. Examples and results write
them as `true` and `false`, but in your code they need the capital letter.

```python example
3 < 5       # True
5 <= 5      # True: less than, or equal
3 == 4      # False: are they equal?
3 != 4      # True: are they different?
1 < 3 < 5   # True: 3 is between them
```

## and, or, not

```python example
age = 20
age >= 18 and age < 65    # True: both are true
age < 18 or age > 65      # False: neither is true
not age < 18              # True: the opposite
```

## Return early

`return` ends the work at once, so what stands after the `if` needs no `else`:

```python example
def ticket(age: int) -> int:
    if age < 12:
        return 5
    return 9


ticket(8)     # 5
ticket(30)    # 9
```

When the answer is itself `True` or `False`, return the test: `return age < 12`.

## Common mistakes

- `=` stores a value and `==` compares two. `if x = 3:` is a `SyntaxError`.
- `if x == 1 or 2:` is always true. Write `if x == 1 or x == 2:`.
- With `score >= 70` before `score >= 90`, the second one is never reached.
