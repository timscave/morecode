Return `True` when `year` is a leap year, and `False` when it is not.

A year is a leap year when it can be divided by 4. Years that can be divided by 100 are the exception:
they are leap years only when they can be divided by 400 as well.

## Examples

**Example 1**

```
Input: year = 2024
Output: true
```

It can be divided by 4, and not by 100.

**Example 2**

```
Input: year = 1900
Output: false
```

It can be divided by 100, but not by 400.

**Example 3**

```
Input: year = 2000
Output: true
```

It can be divided by 400.

## Constraints

- `1 <= year <= 9999`
