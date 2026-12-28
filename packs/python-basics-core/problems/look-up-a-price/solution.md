## Fill it, then look it up

Each name is a key, and its price the value. Once the dictionary is filled, `get` finds the price in one
step, and its second argument is the answer for a name that is missing.

```python
class Solution:
    def look_up_a_price(self, names: list[str], prices: list[int], item: str) -> int:
        menu = {}
        for i in range(len(names)):
            menu[names[i]] = prices[i]
        return menu.get(item, -1)
```

`menu[item]` would work for the things on the menu, but stops with a `KeyError` for soup.

## With zip

`zip` goes over the two lists side by side, and `dict` makes a dictionary of the pairs:

```python
class Solution:
    def look_up_a_price(self, names: list[str], prices: list[int], item: str) -> int:
        return dict(zip(names, prices)).get(item, -1)
```
