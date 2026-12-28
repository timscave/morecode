## Sort, then cut

`sorted` gives a new list. It goes from low to high unless you add `reverse=True`. The slice `[:3]` then
takes the first three.

```python
class Solution:
    def top_three_scores(self, scores: list[int]) -> list[int]:
        return sorted(scores, reverse=True)[:3]
```
