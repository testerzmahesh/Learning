"""Build all Python learning notebooks (lessons 00–11, foundations)."""
from _nb_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, ROOT,
)


# =============================================================================
# 00 — Roadmap
# =============================================================================
build_notebook("00_Roadmap.ipynb", [
    md("""# 🐍 Python Learning Roadmap

> A structured 28-lesson path from absolute beginner to confident Pythonista.
> Every notebook in this folder follows the same layout — concept, examples,
> tricks, facts, three-tier practice, and a recap.

---

## 📚 The Path

### Part 1 · Foundations (must know)
| # | Topic |
|---|-------|
| 01 | Introduction to Python |
| 02 | Variables & Data Types |
| 03 | Numbers & Operators |
| 04 | Strings |
| 05 | Lists |
| 06 | Tuples |
| 07 | Sets |
| 08 | Dictionaries |
| 09 | Conditionals |
| 10 | Loops |
| 11 | Functions |

### Part 2 · Idiomatic Python
| # | Topic |
|---|-------|
| 12 | Lambda, Map, Filter, Reduce |
| 13 | Comprehensions |
| 14 | Modules & Packages |
| 15 | File Handling |
| 16 | Exception Handling |

### Part 3 · Object-Oriented
| # | Topic |
|---|-------|
| 17 | OOP Basics |
| 18 | Inheritance & Polymorphism |

### Part 4 · Advanced
| # | Topic |
|---|-------|
| 19 | Iterators & Generators |
| 20 | Decorators |
| 21 | Regular Expressions |
| 22 | Next Steps |

### Part 5 · Modern Python (new!)
| # | Topic |
|---|-------|
| 23 | Type Hints & Modern Python |
| 24 | Dates, Times & Pathlib |
| 25 | Testing & Debugging |
| 26 | Concurrency & Async |
| 27 | Best Practices, PEP 8 & Style |

### Part 6 · Practice
| # | Topic |
|---|-------|
| 28 | Mega Practice Workbook (60+ problems) |

---

## 🧭 How to use these notebooks

1. **Read top to bottom** — every notebook tells a single story.
2. **Run every code cell.**  Then break it on purpose; learning sticks faster.
3. **Try the practice tiers in order**: 🟢 Warm-up → 🟡 Core → 🔴 Challenge.
4. **Don't peek at solutions** until you've tried for at least 5 minutes.
5. **Type the code yourself.**  Copy-pasting bypasses muscle memory.

---

## 🗺️ Legend (used throughout)

| Symbol | Meaning |
|--------|---------|
| 🎯 | Learning objectives |
| ⚡ | Trick / shortcut |
| 🧠 | Fun fact |
| 🚧 | Pitfall to avoid |
| 🛠️ | Practice exercise |
| ✅ | Solution |
| 📌 | Recap |
| ℹ️  | Note |
| ⚠️ | Watch out |

Happy hacking!  🐍
"""),
])


# =============================================================================
# 01 — Introduction to Python
# =============================================================================
build_notebook("01_Introduction.ipynb", [
    banner("01", "Introduction to Python",
           "Your first steps with the world's most popular general-purpose language.",
           learn=[
               "What Python is and why it became so popular",
               "How to write and run your very first program",
               "How comments and the REPL work",
               "Where to look for help built into the language",
           ]),
    DIVIDER,

    section(1, "What is Python?",
        "Python is a **high-level, interpreted, dynamically-typed** language created\n"
        "by *Guido van Rossum* in 1991.  It reads almost like English and runs on every\n"
        "major operating system.\n\n"
        "**Where you'll find Python in the wild:**\n"
        "- Web — Instagram, YouTube, Reddit\n"
        "- AI / ML — ChatGPT, Stable Diffusion, PyTorch\n"
        "- Data — pandas, NumPy, Jupyter (you're using one now!)\n"
        "- Automation, scripting, scientific computing, even Mars rovers."),
    DIVIDER,

    section(2, "Hello, World!",
        "The classic first program — a tradition since 1972."),
    *example('print("Hello, World!")\nprint("I am learning Python 🐍")'),
    DIVIDER,

    section(3, "Comments",
        "Comments are notes for humans — Python ignores them.\n\n"
        "- `#` starts a **single-line** comment.\n"
        "- Triple-quoted strings `\"\"\"...\"\"\"` are technically strings, but commonly\n"
        "  used as multi-line comments and as *docstrings* (we'll see those soon)."),
    *example('# Single-line comment\n"""\nMulti-line\n   (technically a string)\n"""\nprint("Comments make code readable.")'),
    DIVIDER,

    section(4, "The Zen of Python",
        "Python ships with its own design philosophy — run the cell below."),
    *example("import this"),

    tricks([
        "`import antigravity` opens an XKCD comic — Python's most famous Easter egg.",
        "Type `help(print)` in any cell to see the docs for a built-in.",
        "`dir(obj)` lists every method/attribute of *anything*.",
        "In Jupyter, end a cell with an expression (no `print`) to display its value.",
    ]),

    facts([
        "Python is named after **Monty Python's Flying Circus** — not the snake.",
        "Python is older than Java (1995) and JavaScript (1995).",
        "The official mascot — two intertwined snakes — was chosen later because it looked cooler on logos.",
        "There is only **one** obvious way to do it — that's the Zen.",
    ]),

    *practice(
        warmup=[
            "Print your full name on one line and your favorite hobby on another.",
            "Print the number 42 (no quotes).",
        ],
        core=[
            "Use a single `print` call with `\\n` to output a 3-line poem.",
            "Print `'Python' * 3` and explain to yourself what happened.",
            "Use `help(len)` and read the first line of the docs.",
        ],
        challenge=[
            "Run `import antigravity` (it opens a browser). What did you see?",
            "Use `dir(__builtins__)` and pick 3 names you don't recognise — guess what they do.",
        ],
    ),
    solutions("""# Warm-up
print("Ada Lovelace")
print("Mathematics")

print(42)

# Core
print("Roses are red\\nViolets are blue\\nPython is great\\nAnd so are you")
print("Python" * 3)   # 'PythonPythonPython' — strings can be 'multiplied'
help(len)

# Challenge
import antigravity     # opens a browser tab
print([n for n in dir(__builtins__) if not n.startswith('_')][:20])
"""),

    quiz([
        ("Who created Python?", "Guido van Rossum, in 1991."),
        ("Is Python compiled or interpreted?", "Interpreted (with bytecode under the hood)."),
        ("What symbol starts a single-line comment?", "`#`"),
        ("What does `import this` show?", "The Zen of Python — 19 design principles."),
    ]),

    recap([
        "Python is high-level, interpreted, and reads like English.",
        "`print(...)` outputs to the screen; `#` adds a comment.",
        "The Zen of Python (`import this`) is the language's guiding philosophy.",
        "`help()` and `dir()` are your built-in cheat sheets.",
    ]),

    next_lesson("02", "Variables and DataTypes"),
])


# =============================================================================
# 02 — Variables & Data Types
# =============================================================================
build_notebook("02_Variables_and_DataTypes.ipynb", [
    banner("02", "Variables and Data Types",
           "Boxes that hold values — and the rules they play by.",
           learn=[
               "How to create variables and the rules for naming them",
               "Python's core built-in types: `int`, `float`, `str`, `bool`, `None`",
               "Type conversion (casting) and why it matters",
               "Dynamic typing — what it gives you and what it takes away",
           ],
           prereq=["print()", "comments"]),
    DIVIDER,

    section(1, "Variables",
        "A **variable** is a label that points at a value.  No declaration needed —\n"
        "Python figures out the type the moment you assign.\n\n"
        "```python\nname = \"Alice\"   # str\nage  = 25        # int\ngpa  = 3.9       # float\ncool = True      # bool\n```"),
    *example('name = "Alice"\nage = 25\ngpa = 3.9\nis_student = True\nnothing = None\n\nprint(name, age, gpa, is_student, nothing)\nprint(type(name), type(age), type(gpa), type(is_student), type(nothing))'),
    DIVIDER,

    section(2, "Naming rules & conventions",
        "**Rules** (enforced by Python):\n"
        "- Letters, digits, underscores — but must **not** start with a digit.\n"
        "- Case-sensitive: `age` and `Age` are different variables.\n"
        "- Cannot be a reserved keyword (`if`, `class`, `for`, …).\n\n"
        "**Conventions** (PEP 8 style guide):\n"
        "- `snake_case` for variables and functions.\n"
        "- `CONSTANT_CASE` for constants.\n"
        "- `PascalCase` for classes."),
    *example("import keyword\nprint(keyword.kwlist)   # all reserved words"),
    DIVIDER,

    section(3, "The core built-in types",
        "| Type        | Example          | Used for          |\n"
        "|-------------|------------------|-------------------|\n"
        "| `int`       | `42`             | whole numbers     |\n"
        "| `float`     | `3.14`           | decimals          |\n"
        "| `str`       | `\"hi\"`           | text              |\n"
        "| `bool`      | `True` / `False` | truth values      |\n"
        "| `NoneType`  | `None`           | \"no value\"        |"),
    DIVIDER,

    section(4, "Type conversion (casting)",
        "Use `int()`, `float()`, `str()`, `bool()` to convert between types."),
    *example('x = "10"\ny = int(x) + 5\nprint(y)                        # 15\n\nprint(str(3.14) + " is pi")     # concatenate as string\nprint(bool(0), bool(1), bool(""), bool("x"))  # False True False True'),

    note("Python is **dynamically typed** — a variable can change type at any time. "
         "This gives flexibility but can hide bugs. We'll see *type hints* in lesson 23."),

    tricks([
        "**Multiple assignment** in one line: `a, b, c = 1, 2, 3`.",
        "**Swap** two variables: `a, b = b, a` — no temp needed.",
        "**Walrus** `:=` lets you assign inside an expression (Python 3.8+): `if (n := len(x)) > 10:`.",
        "Underscores in numbers improve readability: `1_000_000` is valid.",
        "`x = y = z = 0` assigns the same value to three names at once.",
    ]),

    facts([
        "Integers have **no max size** — they grow as big as your RAM. Try `2 ** 1000`.",
        "`bool` is a subclass of `int`: `True == 1`, `False == 0`, so `True + True == 2`.",
        "Everything in Python is an object — even integers and `None` have methods.",
        "`None` is a *singleton* — there is exactly one `None` in the whole program.",
    ]),
    *example('print(2 ** 1000)\nprint(True + True + True)   # 3 — bools are ints!'),

    pitfalls([
        "`int(\"3.14\")` raises `ValueError` — use `int(float(\"3.14\"))`.",
        "`bool(\"False\")` is `True` — any non-empty string is truthy.",
        "Reassigning a variable doesn't change others pointing at the old value.",
    ]),

    *practice(
        warmup=[
            "Create `first_name`, `last_name`, `birth_year` and print them all.",
            "Convert the string `\"42\"` to an int and add 8.",
            "Print the type of `5 / 2` and `5 // 2`.",
        ],
        core=[
            "Swap two variables in one line.",
            "Given `radius = 5`, compute and print the circle area (use `3.14159`).",
            "Convert `True + True + False` and predict the result before running.",
        ],
        challenge=[
            "Use multiple assignment to set 5 variables at once.",
            "Why does `int(\"3.14\")` fail but `int(3.14)` work? Demonstrate both.",
            "Use the walrus operator to print the length of a string only if it's > 5.",
        ],
    ),
    solutions("""# Warm-up
first_name, last_name, birth_year = "Ada", "Lovelace", 1815
print(first_name, last_name, birth_year)

print(int("42") + 8)            # 50
print(type(5 / 2), type(5 // 2))   # float, int

# Core
a, b = 10, 20
a, b = b, a
print(a, b)

r = 5
print(3.14159 * r ** 2)

print(True + True + False)      # 2

# Challenge
a, b, c, d, e = 1, 2, 3, 4, 5

# int('3.14') -> ValueError because '3.14' isn't a valid integer literal.
# int(3.14)    -> 3, because Python truncates floats toward zero.
try:
    int("3.14")
except ValueError as err:
    print("error:", err)
print(int(3.14))

s = "Hello, World!"
if (n := len(s)) > 5:
    print(f"string is long: {n} chars")
"""),

    quiz([
        ("What's the difference between `=` and `==`?", "`=` assigns; `==` compares."),
        ("Is `True + 1` legal?", "Yes — `True` is `1`, so it equals `2`."),
        ("What type is `5 / 2`?", "`float` — `/` always returns a float."),
        ("What does `bool(\"\")` return?", "`False` — empty string is falsy."),
    ]),

    recap([
        "Variables are labels; Python infers their type at assignment time.",
        "Core types: `int`, `float`, `str`, `bool`, `NoneType`.",
        "Use `type()` to inspect, and `int()`/`float()`/`str()`/`bool()` to convert.",
        "Pythonic patterns: multi-assignment, tuple swap, walrus operator.",
    ]),

    next_lesson("03", "Numbers and Operators"),
])


# =============================================================================
# 03 — Numbers & Operators
# =============================================================================
build_notebook("03_Numbers_and_Operators.ipynb", [
    banner("03", "Numbers and Operators",
           "Math, comparisons, logic — the verbs of Python.",
           learn=[
               "All arithmetic, comparison and logical operators",
               "When to use `/` vs `//`, and what `%` is good for",
               "Short-circuit evaluation in `and` / `or`",
               "Bitwise operators (a quick taste)",
           ],
           prereq=["variables", "types"]),
    DIVIDER,

    section(1, "Arithmetic",
        "| Op | Meaning        | Example      |\n"
        "|----|----------------|--------------|\n"
        "| `+`  | add          | `2+3 → 5`    |\n"
        "| `-`  | subtract     | `5-2 → 3`    |\n"
        "| `*`  | multiply     | `2*3 → 6`    |\n"
        "| `/`  | true divide  | `7/2 → 3.5`  |\n"
        "| `//` | floor divide | `7//2 → 3`   |\n"
        "| `%`  | remainder    | `7%2 → 1`    |\n"
        "| `**` | power        | `2**10 → 1024` |"),
    *example('a, b = 17, 5\nprint("sum    ", a + b)\nprint("diff   ", a - b)\nprint("product", a * b)\nprint("div    ", a / b)\nprint("floor  ", a // b)\nprint("mod    ", a % b)\nprint("power  ", a ** b)'),
    DIVIDER,

    section(2, "Comparison → bool",
        "`==`, `!=`, `<`, `>`, `<=`, `>=`\n\n"
        "Python supports **chained comparisons** — `18 <= age < 65` works literally."),
    *example('x = 25\nprint(x == 25)         # True\nprint(x != 30)         # True\nprint(18 <= x < 65)    # chained — True'),
    DIVIDER,

    section(3, "Logical operators",
        "`and`, `or`, `not` — they **short-circuit** (stop as soon as the answer is known)."),
    *example('print(True and False)       # False\nprint(True or False)        # True\nprint(not True)             # False\n\n# Short-circuit demo — second part never runs\ndef boom():\n    raise ValueError("should not run")\n\nprint(False and boom())      # short-circuits → False\nprint(True or boom())        # short-circuits → True'),
    DIVIDER,

    section(4, "Assignment shortcuts",
        "`+=`, `-=`, `*=`, `/=`, `//=`, `%=`, `**=` all combine an op with assignment."),
    *example('count = 10\ncount += 5      # count = count + 5\ncount *= 2\nprint(count)    # 30'),
    DIVIDER,

    section(5, "Bitwise (a peek)",
        "`&` and, `|` or, `^` xor, `~` not, `<<` left-shift, `>>` right-shift.\n"
        "Useful for flags, low-level work, and some interview questions."),
    *example('print(bin(12), bin(10))\nprint(12 & 10)        # 8\nprint(12 | 10)        # 14\nprint(12 ^ 10)        # 6\nprint(1 << 4)         # 16  (= 2**4)'),

    tricks([
        "`divmod(a, b)` returns `(a // b, a % b)` in one go.",
        "`n % 2 == 0` is the classic even-number test; `n & 1` is the bitwise version.",
        "Pythonic float-equality: `math.isclose(a, b)` — never compare floats with `==`.",
        "`abs(x)`, `round(x, n)`, `pow(x, y, mod)` are built-in numeric helpers.",
        "Negative power: `2 ** -1` → `0.5`.",
    ]),

    facts([
        "Python ints have arbitrary precision — `2 ** 10000` just works.",
        "`0.1 + 0.2 == 0.3` is `False` — floating-point binary can't represent 0.1 exactly.",
        "`True + True == 2`, `False * 99 == 0` — booleans are ints in disguise.",
        "`5 / 0` raises `ZeroDivisionError`; `5 / 0.0` raises the same.",
    ]),
    *example('print(0.1 + 0.2)              # 0.30000000000000004\nimport math\nprint(math.isclose(0.1 + 0.2, 0.3))   # True'),

    pitfalls([
        "Mixing `int` and `float` always produces a `float` — `5 + 0.0` → `5.0`.",
        "`//` with floats still rounds *toward negative infinity*: `-7 // 2 == -4`.",
        "Don't compare floats with `==`; use `math.isclose()` instead.",
    ]),

    *practice(
        warmup=[
            "Compute the area of a circle with radius 7.",
            "Print whether 17 is even or odd in one line.",
            "Print `2 ** 100` — note Python handles it gracefully.",
        ],
        core=[
            "Given `seconds = 7384`, use `divmod` to print `H:MM:SS`.",
            "Check if 2024 is a leap year (div by 4, not 100, unless 400).",
            "Use bitwise `&` to test if 13 is odd.",
        ],
        challenge=[
            "Compute compound interest: principal 1000, rate 5%, 10 years.",
            "Use `math.isclose` to safely compare `0.1 + 0.2` with `0.3`.",
            "Write a one-liner that returns the last digit of any integer.",
        ],
    ),
    solutions("""# Warm-up
import math
print(math.pi * 7 ** 2)
print("odd" if 17 % 2 else "even")
print(2 ** 100)

# Core
s = 7384
h, rem = divmod(s, 3600)
m, sec = divmod(rem, 60)
print(f"{h}:{m:02d}:{sec:02d}")

y = 2024
print((y % 4 == 0 and y % 100 != 0) or y % 400 == 0)

print(13 & 1)   # 1 → odd

# Challenge
P, r, t = 1000, 0.05, 10
print(P * (1 + r) ** t)              # 1628.89...

print(math.isclose(0.1 + 0.2, 0.3))  # True

print(12345 % 10)                    # 5
"""),

    quiz([
        ("What does `7 // 2` return?", "`3` — floor division."),
        ("Why is `0.1 + 0.2 == 0.3` False?", "Floating-point binary can't represent 0.1 exactly."),
        ("What does `divmod(13, 4)` return?", "`(3, 1)` — quotient and remainder."),
        ("Is `not (5 > 3)` True or False?", "`False` — `5 > 3` is True, so `not` flips it."),
    ]),

    recap([
        "`/` is true division (float), `//` is floor division (int).",
        "Chained comparisons (`a < b < c`) work like math.",
        "`and`/`or` short-circuit — useful for default values and guards.",
        "Use `math.isclose` for float comparison, never `==`.",
    ]),

    next_lesson("04", "Strings"),
])


# =============================================================================
# 04 — Strings
# =============================================================================
build_notebook("04_Strings.ipynb", [
    banner("04", "Strings",
           "Text — Python's most-used data type.",
           learn=[
               "How to create, index, slice and combine strings",
               "The most useful string methods — and which to learn first",
               "Modern formatting with f-strings (and the format mini-language)",
               "Why strings are immutable, and what that means for performance",
           ],
           prereq=["variables"]),
    DIVIDER,

    section(1, "Creating strings",
        "Single, double, or triple quotes — all create a `str`.\n\n"
        "```python\n'hi'   \"hi\"\n'''multi\nline'''\n```\n"
        "Prefix letters change meaning:\n"
        "- `r\"...\"` → raw (no escape processing) — `r\"C:\\Users\"`.\n"
        "- `b\"...\"` → bytes.\n"
        "- `f\"...\"` → f-string (formatted)."),
    *example('s1 = "hello"\ns2 = \'hello\'\ns3 = """multi\nline"""\nprint(s1 == s2, len(s3))\nprint(r"C:\\Users\\new")   # raw — \\n is NOT a newline'),
    DIVIDER,

    section(2, "Indexing & slicing",
        "Strings are sequences of characters.  Index starts at 0; negatives count from the end.\n\n"
        "`s[start:stop:step]` — every part optional."),
    *example('s = "Python"\nprint(s[0], s[-1])     # P n\nprint(s[1:4])          # yth\nprint(s[:3])           # Pyt\nprint(s[3:])           # hon\nprint(s[::-1])         # reversed → "nohtyP"\nprint(s[::2])          # every other char → "Pto"'),
    DIVIDER,

    section(3, "Most-used methods",
        "| Method | What it does |\n"
        "|--------|--------------|\n"
        "| `lower / upper / title` | case change |\n"
        "| `strip / lstrip / rstrip` | remove whitespace |\n"
        "| `replace(a, b)` | substitution |\n"
        "| `split(sep)` | string → list |\n"
        "| `\"x\".join(list)` | list → string |\n"
        "| `startswith / endswith` | predicate |\n"
        "| `find / index` | locate substring |\n"
        "| `count(sub)` | how many times |\n"
        "| `isdigit / isalpha / isspace` | category checks |"),
    *example('s = "  Python is FUN  "\nprint(s.strip())\nprint(s.strip().lower())\nprint(s.replace("FUN", "great"))\nprint(s.split())              # ["Python","is","FUN"]\nprint("-".join(["a","b","c"])) # "a-b-c"\nprint("python".startswith("py"))'),
    DIVIDER,

    section(4, "f-strings — the modern way to format",
        "Available since Python 3.6.  Put any expression inside `{}`.\n\n"
        "**Format spec** comes after `:`."),
    *example('name, age, pi = "Alice", 30, 3.14159\nprint(f"{name} is {age}")\nprint(f"In 5 years: {age + 5}")\n\n# Format spec\nprint(f"pi = {pi:.3f}")        # 3 decimals\nprint(f"{1234567:,}")          # 1,234,567\nprint(f"{0.875:.1%}")          # 87.5%\nprint(f"{42:>10}")             # right-aligned, width 10\nprint(f"{42:0>5}")             # zero-padded → 00042\nprint(f"{name!r}")             # repr → \'Alice\''),

    note("Python 3.8+ debug f-strings: `f\"{x=}\"` prints both the name and value — perfect for debugging."),

    tricks([
        "`s[::-1]` reverses any sequence — strings, lists, tuples.",
        "Membership: `\"abc\" in \"xabcy\"` — fast and readable.",
        "`\"\".join(list_of_strings)` is the **idiomatic** (and fastest) way to build a string.",
        "Multiline strings via parentheses:  `s = (\"line1 \"\\n            \"line2\")`.",
        "`str.translate(str.maketrans(\"abc\", \"xyz\"))` bulk-replaces single chars fast.",
    ]),

    facts([
        "Strings are **immutable** — every \"change\" creates a new string.",
        "All Python strings are Unicode by default (UTF-8 when encoded).",
        "Adjacent string literals **auto-concatenate**:  `\"foo\" \"bar\" == \"foobar\"`.",
        "`str.maketrans` + `translate` is *the* fastest way to do many char replacements at once.",
    ]),

    pitfalls([
        "Don't concatenate in a loop with `+=` — O(n²) for n pieces. Use `\"\".join(parts)`.",
        "`str.replace` is case-sensitive; for case-insensitive use `re.sub`.",
        "`\"True\"` is truthy; `bool(\"False\")` is also `True` (any non-empty string is truthy).",
    ]),

    *practice(
        warmup=[
            "Take `\"  Hello World  \"` and produce `\"HELLO WORLD\"` (no spaces).",
            "Count the letter `'a'` in `\"banana\"`.",
            "Reverse the string `\"hello\"` using slicing.",
        ],
        core=[
            "Check if `\"madam\"` is a palindrome (case-insensitive).",
            "Given `email = \"alice@example.com\"`, print just the domain.",
            "Print the first 3 chars and the last 3 chars of `\"Python\"`.",
            "Format the number `1234567.891` with thousand separators and 2 decimals.",
        ],
        challenge=[
            "Capitalize the first letter of every word: `\"hello world\"` → `\"Hello World\"`.",
            "Replace every vowel in `\"programming\"` with `*`.",
            "Given a date string `\"2026-06-04\"`, swap to `\"04/06/2026\"`.",
        ],
    ),
    solutions("""# Warm-up
print("  Hello World  ".strip().upper())
print("banana".count("a"))
print("hello"[::-1])

# Core
w = "Madam"
print(w.lower() == w.lower()[::-1])

print("alice@example.com".split("@")[1])

s = "Python"
print(s[:3], s[-3:])

print(f"{1234567.891:,.2f}")

# Challenge
print("hello world".title())            # built-in
# or manually:
print(" ".join(w.capitalize() for w in "hello world".split()))

s = "programming"
print("".join("*" if c in "aeiou" else c for c in s))

d, m, y = "2026-06-04".split("-")
print(f"{y}/{m}/{d}")  # oops — the problem says swap to DD/MM/YYYY
print("/".join("2026-06-04".split("-")[::-1]))
"""),

    quiz([
        ("Are strings mutable?", "No — every operation returns a new string."),
        ("What does `\"abc\"[::-1]` return?", "`\"cba\"` — slice with negative step reverses."),
        ("How do you embed an expression in a string?", "Use an f-string: `f\"{expr}\"`."),
        ("Best way to join a list of strings?", "`\"sep\".join(list)` — the idiomatic, fastest way."),
    ]),

    recap([
        "Slicing `s[a:b:c]` gives sub-strings without a loop.",
        "Methods like `split`, `join`, `strip`, `replace` cover 80 % of daily work.",
        "f-strings are the modern formatting tool — learn the format spec mini-language.",
        "Strings are immutable; `\"\".join(parts)` is the fast way to build big strings.",
    ]),

    next_lesson("05", "Lists"),
])


# =============================================================================
# 05 — Lists
# =============================================================================
build_notebook("05_Lists.ipynb", [
    banner("05", "Lists",
           "The flexible, mutable, ordered workhorse of Python collections.",
           learn=[
               "How to create, index, slice and modify lists",
               "Every method you'll use 99 % of the time",
               "The copy trap (and how to escape it)",
               "Sorting with `key=` and a peek at performance",
           ]),
    DIVIDER,

    section(1, "Creating & accessing",
        "Lists are **ordered**, **mutable**, and can hold *anything*."),
    *example('nums  = [1, 2, 3, 4, 5]\nmixed = [1, "two", 3.0, [4, 5], None]\nempty = []\n\nprint(nums[0], nums[-1])       # first / last\nprint(nums[1:4])               # slice\nprint(len(nums), sum(nums))\nprint(3 in nums)               # membership'),
    DIVIDER,

    section(2, "Modifying — methods you'll use every day",
        "| Method | Effect |\n"
        "|--------|--------|\n"
        "| `append(x)` | add to end |\n"
        "| `extend(iter)` | add each item from an iterable |\n"
        "| `insert(i, x)` | insert at position |\n"
        "| `remove(x)` | remove **first** occurrence (`ValueError` if missing) |\n"
        "| `pop(i=-1)` | remove **and return** at index |\n"
        "| `clear()` | empty the list |\n"
        "| `index(x)` | position of first `x` |\n"
        "| `count(x)` | how many `x` |\n"
        "| `sort()` / `reverse()` | in-place |\n"
        "| `copy()` | shallow copy |"),
    *example('fruits = ["apple", "banana", "cherry"]\nfruits.append("date")\nfruits.insert(0, "avocado")\nfruits.extend(["elderberry", "fig"])\nprint(fruits)\nfruits.remove("banana")\nlast = fruits.pop()\nprint("popped:", last, "→", fruits)'),
    DIVIDER,

    section(3, "Sorting",
        "Two flavors:\n"
        "- `lst.sort()` — sorts **in place** (modifies the original).\n"
        "- `sorted(lst)` — returns a **new** sorted list."),
    *example('nums = [3, 1, 4, 1, 5, 9, 2, 6]\nprint(sorted(nums))\nprint(sorted(nums, reverse=True))\n\n# Sort by a key function\nwords = ["banana", "apple", "cherry", "kiwi"]\nprint(sorted(words, key=len))\nprint(sorted(words, key=str.lower))'),
    DIVIDER,

    section(4, "Slicing — read AND write",
        "Slices can be on the **left** of `=` to replace chunks."),
    *example('lst = [1, 2, 3, 4, 5]\nlst[1:4] = [20, 30, 40]\nprint(lst)\n\nlst[::2] = [0, 0, 0]    # replace every other element\nprint(lst)'),

    warn("`b = a` does **not** copy a list — both names point to the same list. "
         "Use `a.copy()` or `a[:]` for a shallow copy, or `copy.deepcopy(a)` for nested data."),
    *example('a = [1, 2, 3]\nb = a               # SAME list!\nb.append(99)\nprint("a:", a)      # also has 99\n\nc = a.copy()        # real (shallow) copy\nc.append(0)\nprint("a:", a, "c:", c)'),

    tricks([
        "List comprehensions are usually clearer than `for`+`append`: `[x*x for x in nums]`.",
        "`*` unpacks lists: `a, *rest, last = [1,2,3,4,5]`.",
        "Combine lists with `+` or `*`: `[0] * 5` makes `[0,0,0,0,0]`.",
        "`sorted(d.items(), key=lambda kv: kv[1])` sorts a dict's items by value.",
        "`list.sort(key=str.lower, reverse=True)` — sorting is hugely customisable.",
    ]),

    facts([
        "Python lists are **dynamic arrays** under the hood → O(1) index, amortised O(1) append.",
        "`list.sort` uses **Timsort** — stable, hybrid merge/insertion sort, invented for Python (2002).",
        "Negative indexing is built into the sequence protocol; no need to compute `len(lst)-1`.",
        "`list(\"hello\")` → `['h','e','l','l','o']` — any iterable becomes a list.",
    ]),

    pitfalls([
        "`[[0]*3]*3` creates 3 references to the **same** inner list — modify one, all change.",
        "`lst.remove(x)` raises if `x` not present — guard with `if x in lst:`.",
        "Modifying a list **while iterating** over it is a classic bug. Iterate over a copy: `for x in lst[:]:`.",
    ]),

    *practice(
        warmup=[
            "Create a list of the first 10 even numbers.",
            "Find the second largest number in `[5, 2, 9, 1, 7]`.",
            "Reverse `[1, 2, 3, 4, 5]` without using `.reverse()`.",
        ],
        core=[
            "Remove duplicates from `[1,2,2,3,3,3,4]` keeping order.",
            "Rotate `[1,2,3,4,5]` left by 2 → `[3,4,5,1,2]`.",
            "Flatten `[[1,2],[3,4],[5,6]]` into `[1,2,3,4,5,6]`.",
            "Sort `[\"banana\",\"apple\",\"Cherry\",\"date\"]` case-insensitively.",
        ],
        challenge=[
            "Given a list of (name, score) tuples, return names sorted by descending score.",
            "Without using `max`, find the largest item in a list.",
            "Write a one-liner that returns the running sum of a list: `[1,2,3,4]` → `[1,3,6,10]`.",
        ],
    ),
    solutions("""# Warm-up
print([2*i for i in range(1, 11)])
print(sorted([5,2,9,1,7])[-2])     # 7
print([1,2,3,4,5][::-1])

# Core
xs = [1,2,2,3,3,3,4]
seen = []
for x in xs:
    if x not in seen: seen.append(x)
print(seen)

lst = [1,2,3,4,5]; k = 2
print(lst[k:] + lst[:k])           # left rotation

m = [[1,2],[3,4],[5,6]]
print([n for row in m for n in row])

print(sorted(["banana","apple","Cherry","date"], key=str.lower))

# Challenge
people = [("Alice", 88), ("Bob", 95), ("Cara", 73)]
print([n for n, _ in sorted(people, key=lambda p: -p[1])])

xs = [3, 7, 2, 9, 4]
m = xs[0]
for x in xs:
    if x > m: m = x
print(m)

from itertools import accumulate
print(list(accumulate([1,2,3,4])))
"""),

    quiz([
        ("How do you safely copy a list?", "`a.copy()` or `a[:]` (shallow); `copy.deepcopy(a)` for nested."),
        ("What does `lst.pop()` return?", "The last element — and removes it from the list."),
        ("How do you sort by a custom key?", "`sorted(lst, key=fn)` or `lst.sort(key=fn)`."),
        ("Why is `[[0]*3]*3` dangerous?", "All three rows share the same inner list reference."),
    ]),

    recap([
        "Lists are mutable, ordered, can mix types — Python's swiss-army collection.",
        "Master the methods table; you'll use these all the time.",
        "Slicing reads *and* writes; use it instead of loops where possible.",
        "Copy with `.copy()`; deep-copy nested data with `copy.deepcopy`.",
    ]),

    next_lesson("06", "Tuples"),
])


# =============================================================================
# 06 — Tuples
# =============================================================================
build_notebook("06_Tuples.ipynb", [
    banner("06", "Tuples",
           "Immutable, fixed-size, lightweight — and surprisingly powerful.",
           learn=[
               "How to create tuples (and the one-element gotcha)",
               "When to choose a tuple over a list",
               "Unpacking — the feature you'll use everywhere",
               "Named tuples for readable record types",
           ],
           prereq=["lists"]),
    DIVIDER,

    section(1, "Creating tuples",
        "Parens are *optional*; the **comma** is what makes a tuple."),
    *example('point = (3, 4)\nalso  = 3, 4              # also a tuple\nsingle = (5,)             # comma is REQUIRED\nempty  = ()\n\nprint(point, type(also), single, empty)\nprint(type((5)), type((5,)))   # int vs tuple — careful!'),
    DIVIDER,

    section(2, "Why tuples?",
        "- **Immutable** — safer when a value shouldn't change.\n"
        "- **Hashable** — can be used as dict keys / set elements (lists can't).\n"
        "- **Slightly faster** to create than a list of the same size.\n"
        "- **Communicates intent** — \"these things belong together and won't change\"."),
    *example('# Tuples can be dict keys\ngrid = {}\ngrid[(0, 0)] = "origin"\ngrid[(1, 2)] = "treasure"\nprint(grid[(1, 2)])\n\n# Lists cannot:\ntry:\n    {[1, 2]: "x"}\nexcept TypeError as e:\n    print("err:", e)'),
    DIVIDER,

    section(3, "Unpacking — the killer feature",
        "Assign multiple variables from a sequence in one line."),
    *example('x, y = (3, 4)\nprint(x, y)\n\na, b, c = 1, 2, 3\nprint(a, b, c)\n\n# Swap — no temp variable\na, b = b, a\nprint(a, b)\n\n# Star captures the rest\nfirst, *middle, last = [1, 2, 3, 4, 5]\nprint(first, middle, last)\n\n# Ignore with _\n_, second, *_ = [10, 20, 30, 40]\nprint(second)'),
    DIVIDER,

    section(4, "Returning multiple values",
        "Python doesn't actually return multiple values — it returns a tuple, "
        "which you unpack on the receiving side."),
    *example('def min_max(xs):\n    return min(xs), max(xs)\n\nlo, hi = min_max([3, 1, 4, 1, 5, 9, 2, 6])\nprint(lo, hi)'),
    DIVIDER,

    section(5, "Named tuples — records with .field access",
        "From `collections.namedtuple` (or `typing.NamedTuple` for typed)."),
    *example('from collections import namedtuple\n\nPoint = namedtuple("Point", ["x", "y"])\np = Point(3, 4)\nprint(p.x, p.y)\nprint(p)              # nice repr: Point(x=3, y=4)\nx, y = p              # still unpacks like a tuple'),

    tricks([
        "`a, b = b, a` — swap variables, no temp.",
        "`for i, value in enumerate(seq):` — tuple unpacking + `enumerate`.",
        "`divmod(13, 5)` returns a tuple → `q, r = divmod(13, 5)`.",
        "Tuples can be nested: `((1, 2), (3, 4))` works fine.",
        "Use `tuple(some_list)` to freeze a list when you need a hashable.",
    ]),

    facts([
        "Tuples are about 10-20 % faster to *create* than lists, but operations on them are similar.",
        "A tuple of immutables is itself immutable — great as dict keys.",
        "Single-element tuple **must** have a trailing comma: `(5,)`.",
        "`zip()` returns an iterator of tuples — that's why for-loop unpacking works.",
    ]),

    pitfalls([
        "`(5)` is just `5` in parentheses — not a tuple. Use `(5,)`.",
        "Tuples *contain* immutable references, but mutable items inside can still change: "
        "`t = ([1,2], 3); t[0].append(99)` works.",
        "You cannot append/remove from a tuple — convert to list, modify, convert back.",
    ]),

    *practice(
        warmup=[
            "Create a tuple of your 3 favorite movies. Print the middle one.",
            "Swap `a, b = 10, 20` in one line.",
            "Create the empty tuple and a one-element tuple containing only `42`.",
        ],
        core=[
            "Write a function returning both sum and product of a list, then unpack on the call site.",
            "Build a dict mapping `(row, col) → value` for a 3×3 multiplication table.",
            "Convert a list `[1,2,3,4,5]` into `first, *mid, last` and print each.",
        ],
        challenge=[
            "Use a `namedtuple` `Person(name, age, city)` and create 3 of them. Sort by age.",
            "Given `coords = [(1,2), (3,4), (5,6)]`, produce two lists `[1,3,5]` and `[2,4,6]` in one line. (Hint: `zip`.)",
            "Why can a tuple be a dict key but not `[1, 2]`? Demonstrate the error and explain.",
        ],
    ),
    solutions("""# Warm-up
movies = ("Inception", "Interstellar", "Matrix")
print(movies[1])

a, b = 10, 20
a, b = b, a; print(a, b)

empty = (); one = (42,)
print(empty, one)

# Core
def sum_prod(xs):
    p = 1
    for x in xs: p *= x
    return sum(xs), p
s, p = sum_prod([1,2,3,4])
print(s, p)

table = {(r, c): r * c for r in range(1, 4) for c in range(1, 4)}
print(table)

first, *mid, last = [1, 2, 3, 4, 5]
print(first, mid, last)

# Challenge
from collections import namedtuple
Person = namedtuple("Person", "name age city")
people = [Person("Alice", 30, "Paris"), Person("Bob", 25, "Tokyo"), Person("Cara", 35, "Lima")]
print(sorted(people, key=lambda p: p.age))

coords = [(1,2), (3,4), (5,6)]
xs, ys = zip(*coords)
print(list(xs), list(ys))

# Tuples are hashable; lists are not — hashable types can be dict keys / set elements.
try:
    {[1, 2]: "x"}
except TypeError as e:
    print("err:", e)
"""),

    quiz([
        ("What makes a tuple — parentheses or comma?", "The comma. `(5)` is an int; `(5,)` is a tuple."),
        ("Can tuples be dict keys?", "Yes — they're immutable & hashable."),
        ("How do you unpack ignoring some values?", "Use `_`: `a, _, c = (1, 2, 3)`."),
        ("Does a function return multiple values?", "No — it returns a tuple you unpack on the caller side."),
    ]),

    recap([
        "Tuples are immutable lists — safer, hashable, slightly faster.",
        "Unpacking is everywhere in Python: swap, multi-return, `enumerate`, `zip`.",
        "Use `namedtuple` (or `dataclass`) when fields deserve names.",
        "Comma makes the tuple — don't forget `(x,)` for single-element.",
    ]),

    next_lesson("07", "Sets"),
])


# =============================================================================
# 07 — Sets
# =============================================================================
build_notebook("07_Sets.ipynb", [
    banner("07", "Sets",
           "Unordered collections of unique items — and lightning-fast membership.",
           learn=[
               "How to create sets (and the empty-set gotcha)",
               "All four set algebra operations: union, intersection, difference, symmetric diff",
               "Why `x in set` is O(1) and `x in list` is O(n)",
               "When to use `frozenset`",
           ]),
    DIVIDER,

    section(1, "Creating sets",
        "Curly braces or `set()`.  ⚠️  `{}` is an **empty dict**, not an empty set!"),
    *example('a = {1, 2, 3, 4}\nempty = set()           # NOT {}\nfrom_list = set([1, 1, 2, 3, 3])   # dedup!\nprint(a, empty, from_list)\nprint(type({}), type(set()))'),
    DIVIDER,

    section(2, "Set algebra",
        "| Op | Method | Meaning |\n"
        "|----|--------|---------|\n"
        "| `\\|`  | `union`                  | items in either |\n"
        "| `&`  | `intersection`           | items in both |\n"
        "| `-`  | `difference`             | in left, not right |\n"
        "| `^`  | `symmetric_difference`   | in exactly one |\n"
        "| `<=` | `issubset`               | every item also in other |\n"
        "| `>=` | `issuperset`             | contains every item of other |"),
    *example('a = {1, 2, 3, 4}\nb = {3, 4, 5, 6}\nprint("union       ", a | b)\nprint("intersection", a & b)\nprint("difference  ", a - b)\nprint("sym diff    ", a ^ b)\nprint("subset      ", {1, 2} <= a)\nprint("disjoint    ", {1, 2}.isdisjoint({3, 4}))'),
    DIVIDER,

    section(3, "Mutating a set",
        "`add`, `remove` (raises if missing), `discard` (silent), `pop` (random), `clear`."),
    *example('s = {1, 2, 3}\ns.add(4)\ns.discard(99)     # silent — no error\ns.update({5, 6}, [7, 8])   # extend with any iterable\nprint(s)'),
    DIVIDER,

    section(4, "Membership — the killer use case",
        "Sets use a hash table → `x in s` is **O(1) average**.  Lists are O(n).  "
        "For large collections this is night-and-day."),
    *example('import time\n\nbig_list = list(range(1_000_000))\nbig_set  = set(big_list)\n\nt = time.perf_counter(); 999_999 in big_list; print(f"list: {time.perf_counter()-t:.5f}s")\nt = time.perf_counter(); 999_999 in big_set;  print(f"set : {time.perf_counter()-t:.5f}s")'),
    DIVIDER,

    section(5, "`frozenset` — the immutable cousin",
        "An immutable set. Hashable, so it can be a dict key or live inside another set."),
    *example('fs = frozenset({1, 2, 3})\nprint(fs)\ncatalog = {fs: "primes-below-5"}\nprint(catalog[fs])'),

    tricks([
        "Deduplicate a list while losing order: `list(set(lst))`.",
        "Deduplicate **keeping order**: `list(dict.fromkeys(lst))` (3.7+).",
        "Find duplicates in a list: `seen=set(); dups={x for x in lst if x in seen or seen.add(x)}`.",
        "Set comprehension: `{x % 5 for x in range(20)}` — same syntax as list comp, with `{}`.",
        "`set.intersection(a, b, c, ...)` works on any number of sets.",
    ]),

    facts([
        "Sets are hash tables; insertion *order is not guaranteed* (don't rely on it).",
        "Only **hashable** objects fit in a set — strings, numbers, tuples-of-hashables. Lists do not.",
        "`bool` is a subclass of `int` → `{True, 1}` is just `{True}` (or `{1}`).",
        "`frozenset` was added so sets could be elements of other sets.",
    ]),

    pitfalls([
        "`{}` is a dict, not a set. Use `set()` for empty.",
        "Cannot index a set: `s[0]` raises `TypeError`.",
        "Adding an unhashable (e.g. a list) raises `TypeError: unhashable type`.",
    ]),

    *practice(
        warmup=[
            "Create a set of vowels and check if `'e'` is in it.",
            "Dedupe `[1,2,2,3,3,3,4]` using a set.",
            "Create the empty set (carefully).",
        ],
        core=[
            "Given two lists of friends, find people in both (intersection) and in neither.",
            "Count unique words in `\"the quick brown fox jumps over the lazy dog the fox\"`.",
            "Check whether `[1,2,3]` has duplicates using a set in one line.",
            "Convert a sentence into a `set` of lowercase words, ignoring punctuation `.,!?`.",
        ],
        challenge=[
            "From two lists `a=[1,2,3,4]`, `b=[3,4,5,6]`, produce `(union, intersection, only_in_a, only_in_b)`.",
            "Given a list of words, find all that are anagrams of `\"listen\"`.",
            "Deduplicate a list while preserving original order — without using `dict.fromkeys`.",
        ],
    ),
    solutions("""# Warm-up
vowels = {"a","e","i","o","u"}
print("e" in vowels)
print(list(set([1,2,2,3,3,3,4])))
print(set())

# Core
a = {"Alice","Bob","Cara"}; b = {"Bob","Dan","Eve"}
print(a & b)
print(set("ABCDE") - (a | b))   # neither — example uses uppercase letters

text = "the quick brown fox jumps over the lazy dog the fox"
print(len(set(text.split())))

lst = [1,2,3]
print(len(lst) != len(set(lst)))

import string
sentence = "Hello, world! Hello there?"
clean = sentence.lower().translate(str.maketrans("", "", string.punctuation))
print(set(clean.split()))

# Challenge
a, b = [1,2,3,4], [3,4,5,6]
A, B = set(a), set(b)
print(A | B, A & B, A - B, B - A)

words = ["enlist", "google", "inlets", "banana", "silent"]
target = sorted("listen")
print([w for w in words if sorted(w) == target])

seen, out = set(), []
for x in [3, 1, 4, 1, 5, 9, 2, 6, 5, 3]:
    if x not in seen:
        seen.add(x); out.append(x)
print(out)
"""),

    quiz([
        ("What does `{}` create?", "An empty **dict**, not an empty set. Use `set()`."),
        ("Why is set membership fast?", "Hash table → O(1) average lookup."),
        ("Can a set contain a list?", "No — lists aren't hashable. Use a tuple."),
        ("Are sets ordered?", "No. Iteration order is an implementation detail; don't rely on it."),
    ]),

    recap([
        "Sets store unique, hashable items in O(1) lookup.",
        "Four key operations: `|`, `&`, `-`, `^`.",
        "`set()` for empty (not `{}`); `frozenset` when you need it hashable.",
        "Great for dedup, membership tests, and set algebra problems.",
    ]),

    next_lesson("08", "Dictionaries"),
])


# =============================================================================
# 08 — Dictionaries
# =============================================================================
build_notebook("08_Dictionaries.ipynb", [
    banner("08", "Dictionaries",
           "Key → value mapping. The most important data structure you'll use daily.",
           learn=[
               "Create, read, update, delete entries",
               "Iterate over keys, values, items",
               "Safe access with `get` and `setdefault`",
               "`Counter`, `defaultdict`, dict comprehensions, and merge syntax",
           ]),
    DIVIDER,

    section(1, "Creating & basic operations",
        "`{key: value, ...}` — keys must be **hashable** (str, int, tuple, frozenset…)."),
    *example('person = {"name": "Alice", "age": 30, "city": "Paris"}\nprint(person["name"])\nperson["email"] = "a@x.com"      # add\nperson["age"] += 1               # update\ndel person["city"]               # delete\nprint(person)\nprint("name" in person, "phone" in person)'),
    DIVIDER,

    section(2, "Safe access",
        "`d[key]` raises `KeyError` if missing. Often you want a default instead."),
    *example('d = {"a": 1}\nprint(d.get("a"))            # 1\nprint(d.get("missing"))      # None (no error)\nprint(d.get("missing", 0))   # 0\n\n# setdefault — get value, OR insert default and return it\ngroups = {}\ngroups.setdefault("fruits", []).append("apple")\ngroups.setdefault("fruits", []).append("pear")\nprint(groups)'),
    DIVIDER,

    section(3, "Iteration",
        "`d.keys()`, `d.values()`, `d.items()` — all return *views* (live, lightweight)."),
    *example('prices = {"apple": 2, "banana": 1, "cherry": 3}\nfor k in prices:                 # default: keys\n    print(k, prices[k])\n\nfor k, v in prices.items():\n    print(f"{k}: ${v}")\n\nprint(sum(prices.values()))\nprint(list(prices.keys()))'),
    DIVIDER,

    section(4, "Dict comprehension",
        "Same idea as list comp, but `{k: v for ...}`."),
    *example('squares = {x: x*x for x in range(6)}\nprint(squares)\n\n# Invert a dict\norig = {"a": 1, "b": 2, "c": 3}\nprint({v: k for k, v in orig.items()})'),
    DIVIDER,

    section(5, "Merging dicts (3.9+)",
        "Use `|` to merge (new dict) or `|=` to update in-place."),
    *example('a = {"x": 1, "y": 2}\nb = {"y": 99, "z": 3}\nprint(a | b)                  # right wins on conflicts\na |= b\nprint(a)'),
    DIVIDER,

    section(6, "`Counter` and `defaultdict`",
        "From `collections` — purpose-built dict subclasses."),
    *example('from collections import Counter, defaultdict\n\n# Counter — counts hashable items\nc = Counter("mississippi")\nprint(c)\nprint(c.most_common(2))           # top 2\n\n# defaultdict — auto-creates default value for missing keys\ngrouped = defaultdict(list)\nfor word in ["apple", "ant", "banana", "berry"]:\n    grouped[word[0]].append(word)\nprint(dict(grouped))'),

    tricks([
        "Build a frequency map in one line: `Counter(items)`.",
        "Find the dict key with the max value: `max(d, key=d.get)`.",
        "Sort by value: `sorted(d.items(), key=lambda kv: kv[1])`.",
        "Merge with default values: `{**defaults, **user}` (or `defaults | user` on 3.9+).",
        "`dict.fromkeys(seq, default)` builds a dict from an iterable of keys.",
        "`d.pop(key, default)` removes safely.",
    ]),

    facts([
        "Since Python 3.7, dicts **officially** preserve insertion order.",
        "Python's dict implementation is famously fast — used internally for object attributes too.",
        "Tuples of immutables can be dict keys: `coords[(x, y)] = value`.",
        "Dict views (`keys()`, `values()`, `items()`) update when the dict updates.",
    ]),

    pitfalls([
        "Using a mutable as a key → `TypeError` (lists, dicts, sets cannot be keys).",
        "Modifying a dict while iterating its keys raises `RuntimeError`. Iterate `list(d)` first.",
        "`d.keys() == other` compares to a set-like view, not a list.",
    ]),

    *practice(
        warmup=[
            "Build a dict mapping each letter of `\"hello\"` to its position.",
            "Get the value for key `\"name\"` from `person`, defaulting to `\"anonymous\"`.",
            "Print the keys and values of `{\"a\":1,\"b\":2}` on separate lines.",
        ],
        core=[
            "Given `prices = {\"apple\":2, \"banana\":1, \"cherry\":3}`, print the most expensive fruit.",
            "Invert `{\"a\":1, \"b\":2}` to `{1:\"a\", 2:\"b\"}` with a comprehension.",
            "Count letter frequencies in `\"the quick brown fox\"` (ignore spaces) using `Counter`.",
            "Group the words `[\"ant\",\"apple\",\"bat\",\"bear\",\"cat\"]` by their first letter using `defaultdict`.",
        ],
        challenge=[
            "Merge two dicts but keep the maximum value when keys collide.",
            "Given a list of student scores `[(\"A\",85),(\"B\",72),(\"A\",90),(\"B\",80)]`, build `{name: average_score}`.",
            "Write a one-liner that returns the second-most-common item in a list.",
        ],
    ),
    solutions("""# Warm-up
print({c: i for i, c in enumerate("hello")})
person = {}
print(person.get("name", "anonymous"))
for k, v in {"a":1,"b":2}.items(): print(k, v)

# Core
prices = {"apple":2,"banana":1,"cherry":3}
print(max(prices, key=prices.get))

orig = {"a":1,"b":2}
print({v: k for k, v in orig.items()})

from collections import Counter, defaultdict
print(Counter(c for c in "the quick brown fox" if c != " "))

g = defaultdict(list)
for w in ["ant","apple","bat","bear","cat"]:
    g[w[0]].append(w)
print(dict(g))

# Challenge
a = {"x": 5, "y": 2, "z": 9}
b = {"x": 8, "y": 1, "w": 4}
print({k: max(a.get(k, float('-inf')), b.get(k, float('-inf'))) for k in a.keys() | b.keys()})

scores = [("A",85),("B",72),("A",90),("B",80)]
grp = defaultdict(list)
for n, s in scores: grp[n].append(s)
print({n: sum(v)/len(v) for n, v in grp.items()})

print(Counter([1,2,2,3,3,3,4]).most_common(2)[1][0])
"""),

    quiz([
        ("How do dicts compare keys?", "By hash and equality. Keys must be hashable."),
        ("Are dicts ordered?", "Yes, since Python 3.7 — by insertion order."),
        ("Difference between `d[k]` and `d.get(k)`?", "`d[k]` raises `KeyError` if missing; `d.get` returns `None` (or a default)."),
        ("How do you merge two dicts in Python 3.9+?", "`a | b` for a new dict, `a |= b` to update in place."),
    ]),

    recap([
        "Dicts are key-value stores with O(1) average lookup.",
        "Prefer `.get(key, default)` and `setdefault` to avoid `KeyError`.",
        "`Counter` and `defaultdict` solve 80 % of \"count\" and \"group-by\" tasks.",
        "Dict comprehensions and `|` merge syntax are idiomatic and concise.",
    ]),

    next_lesson("09", "Conditionals"),
])


# =============================================================================
# 09 — Conditionals
# =============================================================================
build_notebook("09_Conditionals.ipynb", [
    banner("09", "Conditional Statements",
           "Decisions — `if`, `elif`, `else`, ternary, and `match`.",
           learn=[
               "How to write `if / elif / else` with proper indentation",
               "Python's truthy / falsy values",
               "The one-line conditional (ternary)",
               "`match / case` — pattern matching (3.10+)",
           ]),
    DIVIDER,

    section(1, "if / elif / else",
        "Python uses **indentation** (usually 4 spaces) to define a block — no `{}`.\n\n"
        "```python\nif condition:\n    ...\nelif other:\n    ...\nelse:\n    ...\n```"),
    *example('score = 78\nif   score >= 90: grade = "A"\nelif score >= 80: grade = "B"\nelif score >= 70: grade = "C"\nelse:             grade = "F"\nprint("Grade:", grade)'),
    DIVIDER,

    section(2, "Truthy & falsy",
        "Anything can be used as a condition.  **Falsy**: `0`, `0.0`, `\"\"`, `[]`, `{}`, `set()`, `None`, `False`.  "
        "Everything else is **truthy**."),
    *example('items = []\nif not items:\n    print("empty list — falsy")\n\nname = ""\nprint("anonymous" if not name else name)\nprint(bool(0), bool(0.0), bool(""), bool([]), bool(None))'),
    DIVIDER,

    section(3, "Ternary — one-line if/else",
        "`value_if_true if condition else value_if_false`"),
    *example('age = 17\nstatus = "adult" if age >= 18 else "minor"\nprint(status)\n\n# Nested (use sparingly)\nx = 0\nsign = "positive" if x > 0 else "negative" if x < 0 else "zero"\nprint(sign)'),
    DIVIDER,

    section(4, "Chained comparisons",
        "Python lets you write math-like ranges."),
    *example('age = 25\nif 18 <= age < 65:\n    print("working age")\n\nx = 5\nprint(1 < x < 10)         # True'),
    DIVIDER,

    section(5, "`match / case` — pattern matching (3.10+)",
        "Python's modern, structural switch.  Way more than C-style cases."),
    *example('def describe(x):\n    match x:\n        case 0:                       return "zero"\n        case int() if x > 0:          return "positive int"\n        case [a, b]:                  return f"pair {a},{b}"\n        case {"name": str(name)}:     return f"dict with name {name}"\n        case _:                       return "something else"\n\nprint(describe(0))\nprint(describe(7))\nprint(describe([1, 2]))\nprint(describe({"name": "Ada"}))\nprint(describe("hi"))'),

    tricks([
        "**Short-circuit defaults**: `name = user_input or \"anonymous\"`.",
        "**Guard clause** pattern — return early on bad input, keep main flow flat.",
        "Use `in` for membership tests instead of long `or` chains: `if x in {1, 2, 3}:`.",
        "Compare to `None` with `is`, not `==`: `if x is None:`.",
        "`match` supports OR patterns: `case 1 | 2 | 3: ...`.",
    ]),

    facts([
        "Python's `elif` is short for \"else if\" — many languages spell it `else if`.",
        "Indentation is enforced — mixing tabs and spaces is a `TabError`. Always use 4 spaces.",
        "`match` was added in 3.10 (2021) and is inspired by Rust / Scala.",
        "`if __name__ == \"__main__\":` is the most famous Python conditional.",
    ]),

    pitfalls([
        "`if x == None:` works but `if x is None:` is the Pythonic / correct form.",
        "Be careful with `if x:` when `x` could be `0` or `\"\"` — these are falsy!",
        "Don't use mutable defaults in conditions that may surprise you (more in functions).",
    ]),

    *practice(
        warmup=[
            "Given an age, print `\"adult\"` or `\"minor\"`.",
            "Print `\"empty\"` if a list is empty, else its length.",
            "Use a chained comparison to check if a number is in `[0, 100]`.",
        ],
        core=[
            "FizzBuzz for n=15: \"Fizz\" if div by 3, \"Buzz\" if by 5, \"FizzBuzz\" if both, else `str(n)`.",
            "Year leap-year check (`%4`, not `%100`, unless `%400`).",
            "Categorize a temperature: <0 freezing, 0–15 cold, 16–25 mild, >25 hot.",
            "Given a dict `user = {\"name\": ..., \"email\": ...}`, default the name to `\"Guest\"`.",
        ],
        challenge=[
            "Use `match` to classify an input as `int`, `str`, `list of ints`, `tuple of 2`, or `unknown`.",
            "Given a list of grades, count A/B/C/D/F using a single loop.",
            "Implement RPS (rock-paper-scissors) winner logic in 4 lines or fewer.",
        ],
    ),
    solutions("""# Warm-up
age = 17
print("adult" if age >= 18 else "minor")

lst = []
print("empty" if not lst else len(lst))

n = 42
print(0 <= n <= 100)

# Core
n = 15
if n % 15 == 0: print("FizzBuzz")
elif n % 3 == 0: print("Fizz")
elif n % 5 == 0: print("Buzz")
else: print(n)

y = 2024
print((y % 4 == 0 and y % 100 != 0) or y % 400 == 0)

t = 20
print("hot" if t > 25 else "mild" if t >= 16 else "cold" if t >= 0 else "freezing")

user = {"email": "x@y"}
print(user.get("name") or "Guest")

# Challenge
def classify(x):
    match x:
        case int():                                      return "int"
        case str():                                      return "str"
        case [*items] if all(isinstance(i, int) for i in items): return "list of ints"
        case (a, b):                                     return "tuple of 2"
        case _:                                          return "unknown"

for v in [3, "hi", [1,2,3], (1,2), 3.14]:
    print(v, "->", classify(v))

from collections import Counter
print(Counter("ABABCDF"))

def rps(a, b):
    return "draw" if a == b else "A" if (a, b) in {("R","S"),("P","R"),("S","P")} else "B"
print(rps("R","S"))
"""),

    quiz([
        ("How does Python mark a block?", "By indentation — usually 4 spaces."),
        ("What's the ternary syntax?", "`a if cond else b`"),
        ("What are Python's falsy values?", "`0, 0.0, '', [], {}, set(), None, False`."),
        ("Is `match` a switch?", "Yes — but more powerful: it supports patterns, guards, and destructuring."),
    ]),

    recap([
        "`if / elif / else` chains; indentation defines blocks.",
        "Truthy / falsy lets you write `if items:` instead of `if len(items) > 0:`.",
        "Ternary for short choices; `match` for structural pattern matching (3.10+).",
        "Compare to `None` with `is`, not `==`.",
    ]),

    next_lesson("10", "Loops"),
])


# =============================================================================
# 10 — Loops
# =============================================================================
build_notebook("10_Loops.ipynb", [
    banner("10", "Loops",
           "Repeat actions with `for`, `while`, and the helpers `enumerate`/`zip`/`range`.",
           learn=[
               "Iterate over sequences with `for`",
               "When to use `while`",
               "`break`, `continue`, and the rare `for/else`",
               "Idiomatic helpers: `enumerate`, `zip`, `reversed`, `range`",
           ]),
    DIVIDER,

    section(1, "for loops",
        "Iterate over any iterable — list, str, tuple, set, dict, file, generator…\n\n"
        "Use `range(start, stop, step)` for numeric loops.  `stop` is **exclusive**."),
    *example('for i in range(5):\n    print(i, end=" ")\nprint()\n\nfor fruit in ["apple", "banana", "cherry"]:\n    print(fruit)\n\nfor ch in "hi":\n    print(ch)'),
    DIVIDER,

    section(2, "while loops",
        "Loop while a condition is true.  Be sure something inside changes that condition — "
        "otherwise: infinite loop!"),
    *example('n = 5\nfact = 1\nwhile n > 0:\n    fact *= n\n    n -= 1\nprint("5! =", fact)\n\n# Common idiom: read until sentinel\ntokens = iter([1, 2, 3, 0, 4])\nwhile (t := next(tokens, 0)) != 0:\n    print(t)'),
    DIVIDER,

    section(3, "break, continue, else",
        "- `break` → exit the loop immediately.\n"
        "- `continue` → skip to next iteration.\n"
        "- `else` on a loop → runs only if loop ended **without** `break` (handy for searches)."),
    *example('# Primes 2..19\nfor n in range(2, 20):\n    for i in range(2, n):\n        if n % i == 0:\n            break\n    else:\n        print(n, "is prime")\n\n# continue: skip even numbers\nfor i in range(10):\n    if i % 2 == 0: continue\n    print(i, end=" ")\nprint()'),
    DIVIDER,

    section(4, "Idiomatic helpers",
        "These three turn ugly loops into beautiful Python:"),
    *example('# enumerate — index + value\nfor i, fruit in enumerate(["a","b","c"], start=1):\n    print(i, fruit)\n\n# zip — walk multiple iterables in parallel\nnames = ["Alice", "Bob", "Charlie"]\nscores = [90, 85, 95]\nfor n, s in zip(names, scores):\n    print(f"{n}: {s}")\n\n# reversed — iterate backwards (no copy made)\nfor x in reversed(range(5)):\n    print(x, end=" ")\nprint()'),

    tricks([
        "Prefer `for item in lst:` over `for i in range(len(lst)):` — clearer and faster.",
        "Need an index AND a value? Use `enumerate`.",
        "Need to iterate two lists together? Use `zip`.",
        "`zip(*matrix)` transposes a 2-D list.",
        "Use `_` for a loop variable you don't care about: `for _ in range(5): ...`.",
        "Use comprehensions when the body just builds a list/set/dict — see lesson 13.",
    ]),

    facts([
        "Python's `for` is really a `for-each` — iterates over an iterator, not an index.",
        "`for / else` is rare; even many Pythonistas don't know it exists.",
        "`zip` stops at the **shortest** input. Use `itertools.zip_longest` for the longest.",
        "Python 3.10+ added `zip(..., strict=True)` — raises if lengths differ.",
        "`range` is **lazy** — `range(10_000_000)` uses tiny memory.",
    ]),

    pitfalls([
        "Modifying a list **while iterating** it leads to subtle bugs. Iterate `lst[:]` or build a new list.",
        "Using `i += 1` in a `for` loop only changes the local variable — the loop variable resets next iteration.",
        "Don't shadow built-ins as loop names: avoid `for list in ...:` or `for sum in ...:`.",
    ]),

    *practice(
        warmup=[
            "Sum the numbers 1..100 (use `range`).",
            "Print the multiplication table of 7 (7×1 to 7×10).",
            "Print only the even numbers from 1 to 20 using `continue`.",
        ],
        core=[
            "Without using `max`, find the largest in `[3,7,2,9,4]`.",
            "Count vowels in `\"The quick brown fox\"`.",
            "Use `zip` to print pairs from two lists `[1,2,3]` and `[\"a\",\"b\",\"c\"]`.",
            "Use `enumerate(start=1)` to print a numbered list of `[\"a\",\"b\",\"c\"]`.",
        ],
        challenge=[
            "Print a 5×5 multiplication table using nested loops.",
            "Find the first number in `range(100, 1000)` divisible by both 7 and 11 — use `break`.",
            "Use `for/else` to check if a list contains any negative number.",
            "Transpose a 3×3 matrix using `zip(*matrix)`.",
        ],
    ),
    solutions("""# Warm-up
print(sum(range(1, 101)))                # 5050
for i in range(1, 11): print(f"7 x {i} = {7*i}")
for i in range(1, 21):
    if i % 2: continue
    print(i, end=" ")
print()

# Core
nums = [3,7,2,9,4]
m = nums[0]
for x in nums:
    if x > m: m = x
print(m)

text = "The quick brown fox"
print(sum(1 for c in text.lower() if c in "aeiou"))

for a, b in zip([1,2,3], ["a","b","c"]):
    print(a, b)

for i, v in enumerate(["a","b","c"], 1):
    print(f"{i}. {v}")

# Challenge
for r in range(1, 6):
    for c in range(1, 6):
        print(f"{r*c:>4}", end="")
    print()

for n in range(100, 1000):
    if n % 7 == 0 and n % 11 == 0:
        print("first:", n); break

nums = [3, 5, 1, 7]
for x in nums:
    if x < 0:
        print("found negative"); break
else:
    print("no negatives")

m = [[1,2,3], [4,5,6], [7,8,9]]
print([list(row) for row in zip(*m)])
"""),

    quiz([
        ("How do you get both index and value in a loop?", "`for i, v in enumerate(seq):`"),
        ("What does `zip` do when inputs have different lengths?", "Stops at the shortest (unless `strict=True`)."),
        ("When does the `else` of a `for` loop run?", "When the loop completes without a `break`."),
        ("Why use `range` and not a list of numbers?", "`range` is lazy and uses constant memory."),
    ]),

    recap([
        "`for` iterates over any iterable; `while` checks a condition.",
        "`enumerate`, `zip`, `reversed`, `range` are your Pythonic best friends.",
        "`break` / `continue` short-circuit; `else` runs if no `break` fired.",
        "Don't mutate a sequence while iterating over it.",
    ]),

    next_lesson("11", "Functions"),
])


# =============================================================================
# 11 — Functions
# =============================================================================
build_notebook("11_Functions.ipynb", [
    banner("11", "Functions",
           "Package reusable logic — the cornerstone of every clean codebase.",
           learn=[
               "Define functions, return values, write docstrings",
               "Positional, keyword, default, `*args`, `**kwargs` arguments",
               "Variable scope (LEGB) — local, enclosing, global, built-in",
               "First-class functions, type hints, and the mutable-default gotcha",
           ]),
    DIVIDER,

    section(1, "Defining and calling",
        "Use `def`. Use `return` to send a value back (or omit for `None`)."),
    *example('def greet(name):\n    """Return a greeting for the given name."""\n    return f"Hello, {name}!"\n\nprint(greet("World"))\nprint(greet.__doc__)'),
    DIVIDER,

    section(2, "Argument flavors",
        "- **Positional** — passed by order.\n"
        "- **Keyword** — passed by name.\n"
        "- **Default** — `def f(x, y=10):`.\n"
        "- **`*args`** — extra positionals → tuple.\n"
        "- **`**kwargs`** — extra keywords → dict."),
    *example('def add(a, b=0):\n    return a + b\n\nprint(add(3, 4))         # positional\nprint(add(3))            # default\nprint(add(b=5, a=2))     # keyword\n\ndef summary(*nums, **labels):\n    print("nums  :", nums)\n    print("labels:", labels)\n    return sum(nums)\n\nprint(summary(1, 2, 3, tag="demo", id=42))'),
    DIVIDER,

    section(3, "Unpacking arguments",
        "Use `*` and `**` at the **call site** to spread sequences/dicts into arguments."),
    *example('def point(x, y, z):\n    return f"({x},{y},{z})"\n\ncoords = [1, 2, 3]\nprint(point(*coords))\n\nkwargs = {"x": 7, "y": 8, "z": 9}\nprint(point(**kwargs))'),
    DIVIDER,

    section(4, "Scope: LEGB",
        "Python looks up names in this order: **L**ocal → **E**nclosing → **G**lobal → **B**uilt-in."),
    *example('x = "global"\n\ndef outer():\n    x = "enclosing"\n    def inner():\n        x = "local"\n        print("inner sees:", x)\n    inner()\n    print("outer sees:", x)\n\nouter()\nprint("module sees:", x)\n\n# To modify outer scope, use nonlocal / global\ncounter = 0\ndef bump():\n    global counter\n    counter += 1\nbump(); bump(); print(counter)'),
    DIVIDER,

    section(5, "Type hints (3.5+)",
        "Optional annotations — Python doesn't enforce them but tools (mypy, IDEs) check & autocomplete."),
    *example('def greet(name: str, times: int = 1) -> str:\n    return ("Hello " + name + "! ") * times\n\nprint(greet("Sam", 3))\nprint(greet.__annotations__)'),

    warn("**Mutable default gotcha** — never use `[]` or `{}` as a default; it's shared across calls."),
    *example('def bad(x, lst=[]):\n    lst.append(x); return lst\n\nprint(bad(1))   # [1]\nprint(bad(2))   # [1, 2]  😱 — shared!\n\ndef good(x, lst=None):\n    if lst is None: lst = []\n    lst.append(x); return lst\n\nprint(good(1)); print(good(2))   # [1], [2]'),

    tricks([
        "Functions are **first-class objects** — pass them as args, store in lists, return them.",
        "`lambda` is a one-line anonymous function — handy as a callback (lesson 12).",
        "Use `from typing import Optional, List, Dict` (3.5–3.8) or builtin generics `list[int]` (3.9+).",
        "Force keyword-only args with `*`:  `def f(a, *, b): ...`  — caller MUST write `b=`.",
        "Force positional-only with `/`:  `def f(a, b, /): ...`  — caller may NOT write `a=`.",
        "`functools.partial(f, x=10)` pre-fills arguments.",
    ]),

    facts([
        "Python functions can return **multiple values** — really, a tuple you unpack.",
        "A function with `yield` becomes a **generator** instead (lesson 19).",
        "`def` is itself an executable statement — you can define functions inside `if` / loops.",
        "Functions own their docstring at `f.__doc__`; `help(f)` shows it.",
    ]),

    pitfalls([
        "Mutable defaults — see the warning above. Always use `None` and create inside.",
        "Shadowing built-ins as parameter names (`list`, `dict`, `id`) hides them inside the function.",
        "Forgetting to `return` — Python silently returns `None`.",
    ]),

    *practice(
        warmup=[
            "Write `is_even(n)` returning True/False.",
            "Write `square(x)` and call it on the numbers 1..5 in a loop.",
            "Write `greet(name='Guest')` with a default argument.",
        ],
        core=[
            "Write `fizzbuzz(n)` returning `\"Fizz\"`, `\"Buzz\"`, `\"FizzBuzz\"`, or `str(n)`.",
            "Write `mean(*nums)` averaging any number of arguments (return 0 if empty).",
            "Write `factorial(n)` recursively.",
            "Write `safe_div(a, b)` returning `None` on division by zero.",
        ],
        challenge=[
            "Write `apply(fn, *args)` that calls `fn(*args)` and returns the result.",
            "Write `make_counter()` that returns a function which returns 1, 2, 3, … on successive calls (use `nonlocal`).",
            "Write a function with both `*args` and `**kwargs` that prints them on separate lines.",
            "Use type hints: `def merge(a: dict, b: dict) -> dict:` — make it return a merged copy.",
        ],
    ),
    solutions("""# Warm-up
def is_even(n): return n % 2 == 0

def square(x): return x*x
for i in range(1, 6): print(square(i))

def greet(name="Guest"): return f"Hello, {name}"

# Core
def fizzbuzz(n):
    if n % 15 == 0: return "FizzBuzz"
    if n % 3 == 0:  return "Fizz"
    if n % 5 == 0:  return "Buzz"
    return str(n)

def mean(*nums): return sum(nums) / len(nums) if nums else 0

def factorial(n): return 1 if n <= 1 else n * factorial(n-1)

def safe_div(a, b):
    try: return a / b
    except ZeroDivisionError: return None

# Challenge
def apply(fn, *args): return fn(*args)

def make_counter():
    n = 0
    def step():
        nonlocal n; n += 1; return n
    return step
c = make_counter(); print(c(), c(), c())

def show(*args, **kwargs):
    for a in args: print("arg:", a)
    for k, v in kwargs.items(): print(f"kw : {k}={v}")

def merge(a: dict, b: dict) -> dict:
    return {**a, **b}
"""),

    quiz([
        ("What does a function without `return` return?", "`None`."),
        ("What is `*args` for?", "Collect extra positional arguments into a tuple."),
        ("Why are mutable defaults dangerous?", "They're shared across every call — modifications persist."),
        ("What is LEGB?", "Lookup order for names: Local → Enclosing → Global → Built-in."),
    ]),

    recap([
        "Functions package logic; signatures support positional, keyword, default, `*args`, `**kwargs`.",
        "Always use `None` as a default for mutable parameters.",
        "Type hints are optional but make code self-documenting.",
        "Functions are first-class — pass them around, return them, store them.",
    ]),

    next_lesson("12", "Lambda Map Filter Reduce"),
])

print("\nPart 1 (lessons 00–11) built in", ROOT.resolve())
