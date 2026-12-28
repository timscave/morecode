+++
title = "Dictionaries and sets"
topics = ["Dictionaries and sets"]
overview = "Look things up by name"
problems = ["look-up-a-price", "most-common-letter", "how-many-different"]
+++

A list finds a value by its position. A **dictionary** finds it by a **key**, such as a name.

## Look up and add

```python example
prices = {"tea": 2, "cake": 4}
prices["cake"]          # 4
prices["soup"] = 6      # a new key
prices["tea"] = 3       # a new value for an old key
prices                  # {"tea": 3, "cake": 4, "soup": 6}
"milk" in prices        # False: looks at the keys
len(prices)             # 3
```

Each key is there once. `{}` is an empty dictionary.

## A key that may be missing

`prices["milk"]` stops with a `KeyError`. `get` gives a value of your choice instead:

```python example
prices = {"tea": 3}
prices.get("tea", 0)     # 3
prices.get("milk", 0)    # 0
```

## Count things

This is the most useful thing a dictionary does in interview problems.

```python example
votes = ["red", "blue", "red"]
counts = {}
for vote in votes:
    counts[vote] = counts.get(vote, 0) + 1

counts    # {"red": 2, "blue": 1}
```

A new colour starts from 0. One that is there already goes up by 1.

## Go over it

```python example
prices = {"tea": 3, "cake": 4}
menu = []
for name, price in prices.items():
    menu.append(f"{name}: {price}")

menu    # ["tea: 3", "cake: 4"]
```

`for name in prices:` gives only the keys.

## Sets

A **set** has no order, and holds each value once. It is made to answer "have I seen this?" fast.

```python example
seen = set()
seen.add(5)
seen.add(5)
len(seen)              # 1
5 in seen              # True
len(set([3, 1, 3]))    # 2: the repeat is gone
```

`in` has to search a list from the start. In a set or a dictionary it takes one step, however large it is.

## Common mistakes

- `{}` is an empty dictionary. An empty set is `set()`.
- A set has no positions: `seen[0]` is a `TypeError`.
- A key cannot be a list, as a list can change. Use a tuple, `(1, 2)`: a list that cannot.
