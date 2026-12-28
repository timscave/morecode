## A small function, used by the other

`square` knows how to do one thing. `sum_of_squares` does not have to know how: it calls `square` for each
number, and adds what comes back.

```python
def square(x: int) -> int:
    return x * x


class Solution:
    def sum_of_squares(self, nums: list[int]) -> int:
        total = 0
        for x in nums:
            total += square(x)
        return total
```

`total` starts at 0, so an empty list gives 0 with no extra test.
