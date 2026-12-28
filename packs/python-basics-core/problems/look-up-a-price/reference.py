class Solution:
    def look_up_a_price(self, names: list[str], prices: list[int], item: str) -> int:
        menu = {}
        for i in range(len(names)):
            menu[names[i]] = prices[i]
        return menu.get(item, -1)
