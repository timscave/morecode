## Walk the chain

You cannot ask for the third node by its position. You start at the first, and each node tells you which one
comes next. The walk ends when `next` gives `None`.

```python
class Solution:
    def add_up_a_linked_list(self, head: "ListNode | None") -> int:
        total = 0
        node = head
        while node is not None:
            total += node.val
            node = node.next
        return total
```

Without the line `node = node.next` the loop would stay at the first node for ever. This walk is the start of
nearly every [linked list](wiki:linked-list) problem.
