class Solution:
    def how_many_halvings(self, n: int) -> int:
        count = 0
        while n > 1:
            n = n // 2
            count += 1
        return count
