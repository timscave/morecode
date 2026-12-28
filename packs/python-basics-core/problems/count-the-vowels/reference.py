class Solution:
    def count_the_vowels(self, word: str) -> int:
        count = 0
        for letter in word:
            if letter in "aeiou":
                count += 1
        return count
