## Append, then return

`append` puts the item at the end of the list you already have. It does not hand the list back, so return
the list on the next line.

```python
class Solution:
    def add_to_the_end(self, items: list[str], item: str) -> list[str]:
        items.append(item)
        return items
```

`return items.append(item)` looks shorter, but returns `None`.

## A new list

`+` joins two lists into a new one, and leaves `items` as it was. The brackets around `item` make it a
list of one.

```python
class Solution:
    def add_to_the_end(self, items: list[str], item: str) -> list[str]:
        return items + [item]
```
