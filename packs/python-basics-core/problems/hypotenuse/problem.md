A triangle has a right angle, and the two sides beside it are `a` and `b` long. Return the length of the
third side, the longest one.

Its length is the square root of `a * a + b * b`. A tiny rounding difference in your answer is accepted.

## Examples

**Example 1**

```
Input: a = 3, b = 4
Output: 5.0
```

`9 + 16` is `25`, and the square root of `25` is `5`.

**Example 2**

```
Input: a = 1, b = 1
Output: 1.4142135623730951
```

The square root of `2`.

**Example 3**

```
Input: a = 5, b = 12
Output: 13.0
```

## Constraints

- `1 <= a, b <= 1000`
