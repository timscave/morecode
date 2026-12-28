## Keep the balance in the object

`__init__` runs once, when the account is opened. It stores the balance on `self`, the account itself, so it
is still there at the next call.

```python
class BankAccount:
    def __init__(self, balance: int):
        self.balance = balance

    def deposit(self, amount: int) -> int:
        self.balance += amount
        return self.balance

    def withdraw(self, amount: int) -> int:
        if amount <= self.balance:
            self.balance -= amount
        return self.balance
```

`withdraw` only changes the balance when there is enough. Either way it ends by returning what is in the
account now.
