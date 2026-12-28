A café sells the things in `names`. The price of `names[0]` is `prices[0]`, the price of `names[1]` is
`prices[1]`, and so on. Return the price of `item`, or `-1` when the café does not sell it.

Put the names and prices in a dictionary first, and look the item up in it.

## Examples

**Example 1**

```
Input: names = ["tea", "cake"], prices = [2, 4], item = "cake"
Output: 4
```

**Example 2**

```
Input: names = ["tea", "cake"], prices = [2, 4], item = "soup"
Output: -1
```

There is no soup.

**Example 3**

```
Input: names = ["juice"], prices = [3], item = "juice"
Output: 3
```

## Constraints

- `1 <= len(names) <= 1000`, and `prices` is as long as `names`.
- The names are all different, each of `1` to `20` lowercase letters.
- `1 <= prices[i] <= 100`
