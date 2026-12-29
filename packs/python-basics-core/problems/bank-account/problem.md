Write a class `BankAccount` that remembers how much money is in an account:

- `BankAccount(balance)` opens an account with `balance` in it.
- `deposit(amount)` adds `amount`, and returns the new balance.
- `withdraw(amount)` takes `amount` out, and returns the new balance. When there is not enough money, it
  takes nothing, and returns the balance as it was.

Each case opens one account and makes the `calls` on it, in order. The output has what each call returned.

## Examples

**Example 1**

```
Input: balance = 10, calls = [["deposit", 5], ["withdraw", 12]]
Output: [15, 3]
```

**Example 2**

```
Input: balance = 20, calls = [["withdraw", 50], ["withdraw", 20]]
Output: [20, 0]
```

There is not enough for `50`, so the balance stays `20`.

**Example 3**

```
Input: balance = 0, calls = [["deposit", 1], ["deposit", 1]]
Output: [1, 2]
```

## Constraints

- `0 <= balance <= 1000`
- `1 <= amount <= 1000`
- `1` to `100` calls
