## One name, then all of them

`tidy` deals with a single name: `strip` first, then `capitalize` on what `strip` gave back. The method only
has to go over the list and collect the results.

```python
def tidy(name: str) -> str:
    return name.strip().capitalize()


class Solution:
    def tidy_the_names(self, names: list[str]) -> list[str]:
        result = []
        for name in names:
            result.append(tidy(name))
        return result
```

The order counts. With the spaces still there, `capitalize` would find a space in first place and leave the
name without its capital.
