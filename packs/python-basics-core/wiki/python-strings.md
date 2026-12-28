+++
title = "Strings"
topics = ["Strings"]
overview = "Work with text"
problems = ["greeting", "first-and-last-letter"]
+++

A piece of text is a **string**, `str` for short. It stands between quotes, `"like this"` or `'like this'`.

## Join and fill in

```python example
name = "Ada"
"Hi " + name                 # "Hi Ada"
f"{name} is {30 + 6}"        # "Ada is 36"
len(name)                    # 3: how many characters
```

The one that starts with `f` is an **f-string**: Python works out what is between the braces and puts it in
the text. It takes numbers too.

## Pick out letters

Each character has a position, and the first one is **0**. A negative position counts from the end.

```python example
word = "python"
word[0]       # "p"
word[2]       # "t"
word[-1]      # "n": the last one
word[1:4]     # "yth": from 1 up to 4, without 4
word[:2]      # "py": from the start
word[::-1]    # "nohtyp": back to front
```

`word[1:4]` is a **slice**. It leaves out the end position, so it is 4 - 1 = 3 letters long.

## Useful methods

A method is something a value can do. Write it after the value and a dot.

```python example
text = "  Hello World "
text.strip()                 # "Hello World": no spaces around it
text.strip().lower()         # "hello world"
"abc".upper()                # "ABC"
"banana".replace("a", "o")   # "bonono"
"nan" in "banana"            # True
"python".startswith("py")    # True
```

None of these change the string. Each gives a **new** one, so keep it: `text = text.strip()`.

## Numbers and strings

`"5"` is a text and `5` is a number. You can turn one into the other:

```python example
str(5) + "0"      # "50"
int("5") + 1      # 6
```

## Common mistakes

- `"Age: " + 5` is a `TypeError`. Write `f"Age: {5}"` or `"Age: " + str(5)`.
- The last letter of a word of 6 letters is at 5. `word[6]` is an `IndexError`.
- `word[0] = "P"` does not work: a string cannot be changed. Make a new one, `"P" + word[1:]`.
