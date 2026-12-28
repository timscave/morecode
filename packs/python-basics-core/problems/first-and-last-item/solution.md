## Two positions in new brackets

A list has positions like a string: `0` is the first and `-1` the last. Putting two values between square
brackets makes a new list of them.

```python
class Solution:
    def first_and_last_item(self, nums: list[int]) -> list[int]:
        return [nums[0], nums[-1]]
```
