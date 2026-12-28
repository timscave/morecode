## An f-string

In a string that starts with `f`, Python replaces `{name}` with the value of `name`. Everything else
stays as you typed it.

```python
class Solution:
    def greeting(self, name: str) -> str:
        return f"Hello, {name}!"
```

Joining the pieces with `+` gives the same: `"Hello, " + name + "!"`.
