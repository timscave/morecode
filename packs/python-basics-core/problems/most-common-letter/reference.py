class Solution:
    def most_common_letter(self, word: str) -> str:
        counts = {}
        for letter in word:
            counts[letter] = counts.get(letter, 0) + 1

        best = ""
        most = 0
        for letter, count in counts.items():
            if count > most:
                best = letter
                most = count
        return best
