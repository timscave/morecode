A linked list is a chain of nodes. Each node has a number, `node.val`, and the node after it, `node.next`,
which is `None` for the last one. `head` is the first node. Return the sum of all the numbers.

The examples write a chain as its numbers in order, but your code gets the first node, not a Python list.
For an empty chain, written `[]`, `head` is `None`.

## Examples

**Example 1**

```
Input: head = [4, 1, 5]
Output: 10
```

Three nodes: `4`, then `1`, then `5`.

**Example 2**

```
Input: head = [7]
Output: 7
```

**Example 3**

```
Input: head = []
Output: 0
```

`head` is `None`: there is no node at all.

## Constraints

- The chain has `0` to `1000` nodes.
- `-1000 <= node.val <= 1000`
