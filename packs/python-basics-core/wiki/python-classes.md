+++
title = "Classes"
topics = ["Classes"]
overview = "Your own kind of value, and the nodes of lists, trees and graphs"
problems = ["bank-account", "add-up-a-linked-list"]
+++

A **class** describes a kind of thing: what each one remembers, and what it can do. You need only a little of
it for interview problems.

## Write one

```python example
class Dog:
    def __init__(self, name: str):
        self.name = name
        self.tricks = []

    def learn(self, trick: str) -> None:
        self.tricks.append(trick)


rex = Dog("Rex")
rex.learn("sit")
rex.name      # "Rex"
rex.tricks    # ["sit"]
```

- `Dog("Rex")` makes one dog, an **object**. Every dog has a name and tricks of its own.
- `__init__` runs once, when the object is made. It says what the object starts with.
- `self` is the object itself. What you keep as `self.name` is still there later.
- A function in a class is a **method**. Python fills in `self`: you call `rex.learn("sit")`.

That is what `class Solution` is too. MoreCode makes one, and calls your method on it.

## Nodes that point to each other

A **node** is a small object with a value and a way to other nodes. This is a node of a linked list:

```python example
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next


third = ListNode(9)
second = ListNode(8, third)
first = ListNode(5, second)

first.val               # 5
first.next.val          # 8
first.next.next.val     # 9
third.next is None      # True: nothing comes after it
```

To walk along the chain, start at the first node and go to `next` until there is none:

```python example
count = 0
node = first
while node is not None:
    count += 1
    node = node.next

count    # 3
```

`node = node.next` does not change the chain. It only makes the name `node` point to the next one.

## Trees and graphs

They are the same idea with more than one way on. A tree's node has a `left` and a `right`. A graph's node has
a list of neighbors.

```python example
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


class Node:
    def __init__(self, val=0):
        self.val = val
        self.neighbors = []


root = TreeNode(1, TreeNode(2), TreeNode(3))
root.right.val    # 3

a = Node(1)
b = Node(2)
a.neighbors.append(b)
b.neighbors.append(a)
a.neighbors[0].val    # 2
```

In a problem these classes are there already, written as a comment above your code.

## Common mistakes

- `name = name` in `__init__` keeps nothing. It has to be `self.name = name`.
- Without `node = node.next`, the loop stays at one node for ever.
- `None` has no `val`. Test `node is not None` before you read `node.val`.

## Where to go now

You know enough to start on Algorithms. Begin with [Big-O](wiki:big-o), which says how fast a solution is,
and then [Arrays & Hashing](wiki:arrays-and-hashing), which uses the lists and dictionaries you have just
learned.
