+++
title = "Lists"
topics = ["Lists"]
overview = "Keep many values in order"
problems = ["first-and-last-item", "add-to-the-end"]
+++

A **list** holds values in order, between square brackets. It is what most interview problems give you.

## Read from it

Positions work as in a string: the first is 0, and -1 is the last.

```python example
nums = [5, 2, 9]
nums[0]       # 5
nums[-1]      # 9
nums[:2]      # [5, 2]: a slice is a new list
len(nums)     # 3
2 in nums     # True
```

`list[int]` is a list of whole numbers, and `list[str]` a list of strings. `[]` is an empty list.

## Change it

Unlike a string, a list can be changed.

```python example
nums = [5, 2, 9]
nums[1] = 4
# Put 7 at the end.
nums.append(7)
nums              # [5, 4, 9, 7]
nums.pop()        # 7: takes the last one off, and gives it to you
nums              # [5, 4, 9]
```

## Join two

```python example
[1, 2] + [3]    # [1, 2, 3]
[0] * 4         # [0, 0, 0, 0]
```

`+` makes a new list and leaves the two old ones alone.

## Two names, one list

`b = a` does not copy a list. It gives the same list a second name.

```python example
a = [1, 2]
b = a
c = a.copy()
b.append(3)
a    # [1, 2, 3]: changed through b
c    # [1, 2]
```

## Common mistakes

- `nums = nums.append(7)` loses your list. `append` changes it and gives back `None`.
- `nums[3]` in a list of three is an `IndexError`. The last position is 2.
- `nums[0]` and `nums[-1]` fail on an empty list. Test it first with `if not nums:`.
