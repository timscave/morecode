Return the three highest of `scores`, the highest first. When the same score comes more than once, each one
counts.

## Examples

**Example 1**

```
Input: scores = [50, 90, 70, 80]
Output: [90, 80, 70]
```

**Example 2**

```
Input: scores = [10, 30, 30, 20]
Output: [30, 30, 20]
```

The two scores of `30` take two of the three places.

**Example 3**

```
Input: scores = [1, 2, 3]
Output: [3, 2, 1]
```

## Constraints

- `3 <= len(scores) <= 1000`
- `0 <= scores[i] <= 100`
