## Hint 1

In `__init__`, keep the money with `self.balance = balance`. The other methods read and change
`self.balance`: a name without `self.` is forgotten when the method ends.
