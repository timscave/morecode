## One test at a time

Begin with the rarest case. Once 400 is dealt with, any year that can be divided by 100 is not a leap
year, and only then does 4 decide.

```python
class Solution:
    def leap_year(self, year: int) -> bool:
        if year % 400 == 0:
            return True
        if year % 100 == 0:
            return False
        return year % 4 == 0
```

The last line returns the comparison itself, which already is `True` or `False`.

## In one line

The same rule, joined with `and` and `or`:

```python
class Solution:
    def leap_year(self, year: int) -> bool:
        return year % 400 == 0 or (year % 4 == 0 and year % 100 != 0)
```
