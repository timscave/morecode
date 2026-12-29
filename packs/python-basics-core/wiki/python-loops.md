+++
title = "Loops"
topics = ["Loops"]
overview = "Do something again and again"
problems = ["count-the-vowels", "fizzbuzz", "how-many-halvings"]
+++

A loop runs the same lines many times. `for` goes over things one by one. `while` goes on until a test is no
longer true.

## for: once for each

```python example
total = 0
for price in [4, 2, 9]:
    total += price

total    # 15
```

The name `price` is 4 the first time, then 2, then 9. `total += price` is short for `total = total + price`.
A string works in the same way, letter by letter.

This is a pattern you will use all the time: start with a result **before** the loop, change it **in** the
loop, use it **after**.

## range: count

```python example
list(range(3))         # [0, 1, 2]
list(range(1, 4))      # [1, 2, 3]: stops before 4
list(range(3, 0, -1))  # [3, 2, 1]: down, one at a time
```

`for i in range(5):` runs five times. `for i in range(len(nums)):` gives every position of a list.

```python example
doubled = []
for i in range(1, 4):
    doubled.append(i * 2)

doubled    # [2, 4, 6]
```

## while: until it is done

Use it when you do not know how many times the loop has to run.

```python example
money = 20
days = 0
while money >= 6:
    money -= 6
    days += 1

days     # 3
money    # 2
```

Python tests before each round. When the test is false from the start, the loop never runs.

## Leave early, or skip one

```python example
found = 0
for n in [3, 8, -1, 5, 40, 7]:
    if n < 0:
        continue    # skip this one
    if n > 10:
        break       # leave the loop
    found += n

found    # 16: 3 + 8 + 5
```

## Common mistakes

- A `while` whose test never becomes false runs for ever. MoreCode stops it, and says so.
- `return` inside the loop ends it at the first item. To return after the loop, move it to the left.
- `range(1, n)` stops at `n - 1`. To include `n`, write `range(1, n + 1)`.
- Do not add to a list, or take from it, while a `for` goes over it. Build a new list.
