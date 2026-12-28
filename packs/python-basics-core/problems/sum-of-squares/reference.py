def square(x: int) -> int:
    return x * x


class Solution:
    def sum_of_squares(self, nums: list[int]) -> int:
        total = 0
        for x in nums:
            total += square(x)
        return total
