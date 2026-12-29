def tidy(name: str) -> str:
    return name.strip().capitalize()


class Solution:
    def tidy_the_names(self, names: list[str]) -> list[str]:
        result = []
        for name in names:
            result.append(tidy(name))
        return result
