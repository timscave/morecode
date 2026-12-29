## Build the list

`range(1, n + 1)` gives the numbers from 1 to `n`, as a range stops just before its end. For each one, an
`if` with its `elif`s picks the string.

```python
class Solution:
    def fizzbuzz(self, n: int) -> list[str]:
        result = []
        for i in range(1, n + 1):
            if i % 3 == 0 and i % 5 == 0:
                result.append("FizzBuzz")
            elif i % 3 == 0:
                result.append("Fizz")
            elif i % 5 == 0:
                result.append("Buzz")
            else:
                result.append(str(i))
        return result
```

"Both" has to be tested first. If `i % 3 == 0` came first, 15 would be a plain `Fizz`, and the other tests
would be skipped.
