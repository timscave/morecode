## What is left after the tens

`347` is 34 tens and 7 more. `n % 10` divides by 10 and gives only what is left over, which is always
the last digit.

```python
class Solution:
    def last_digit(self, n: int) -> int:
        return n % 10
```

The other half is `n // 10`: it gives `34`, the number without its last digit.
