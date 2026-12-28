class Solution:
    def top_three_scores(self, scores: list[int]) -> list[int]:
        return sorted(scores, reverse=True)[:3]
