class Solution:
    def reverse_the_words(self, sentence: str) -> str:
        words = sentence.split()
        return " ".join(words[::-1])
