## Test what is left over

`n % 2` is `0` for an even number and `1` for an odd one, for negative numbers too. The `if` picks which
of the two strings to return.

```python
class Solution:
    def even_or_odd(self, n: int) -> str:
        if n % 2 == 0:
            return "even"
        return "odd"
```

There is no `else`: `return` ends the method, so the last line only runs when the test was false. With an
`else` it would do the same.
