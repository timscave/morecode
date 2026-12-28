## Hint 1

Start with `menu = {}`. With `for i in range(len(names)):`, the line `menu[names[i]] = prices[i]` adds one
entry. `menu.get(item, -1)` gives `-1` when the item is not there.
