## Let a set drop the repeats

A set holds each value once. Making one out of the list drops every repeat, and `len` counts what is left.

```python
class Solution:
    def how_many_different(self, nums: list[int]) -> int:
        return len(set(nums))
```
