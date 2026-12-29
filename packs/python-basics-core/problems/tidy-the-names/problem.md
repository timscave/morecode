People typed their names into a form, some with spaces around them and some in the wrong case. Return the
names in the same order, each with no spaces around it, a capital first letter and the rest lowercase.

Write a function of your own, above the class, that tidies **one** name. Then call it for each of them.

## Examples

**Example 1**

```
Input: names = ["  ada ", "GRACE"]
Output: ["Ada", "Grace"]
```

**Example 2**

```
Input: names = ["Linus"]
Output: ["Linus"]
```

This one was tidy already.

**Example 3**

```
Input: names = ["mARY", " bo"]
Output: ["Mary", "Bo"]
```

## Constraints

- `1 <= len(names) <= 1000`
- Each name has `1` to `20` letters, and maybe spaces before or after them.
