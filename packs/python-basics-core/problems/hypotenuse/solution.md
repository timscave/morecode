## Borrow the square root

`import math` makes the functions of the `math` library available, each after `math.` and a dot. The import
goes at the top of the file.

```python
import math


class Solution:
    def hypotenuse(self, a: int, b: int) -> float:
        return math.sqrt(a * a + b * b)
```

The library even has this very function: `math.hypot(a, b)`. And without any library, a power of one half is
a square root too: `(a * a + b * b) ** 0.5`.
