class Solution:
    def add_up_a_linked_list(self, head: "ListNode | None") -> int:
        total = 0
        node = head
        while node is not None:
            total += node.val
            node = node.next
        return total
