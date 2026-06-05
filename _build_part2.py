"""Build Python learning notebooks — Part 2: lessons 12–22 (idiomatic, OOP, advanced)."""
from _nb_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, ROOT,
)


# =============================================================================
# 12 — Lambda, Map, Filter, Reduce
# =============================================================================
build_notebook("12_Lambda_Map_Filter_Reduce.ipynb", [
    banner("12", "Lambda, Map, Filter, Reduce",
           "Tiny anonymous functions and the functional trio.",
           learn=[
               "When (and when not) to use `lambda`",
               "`map`, `filter`, `reduce` — what they do and what to prefer instead",
               "Sorting with a `key=` function",
               "The functional vs. comprehension trade-off",
           ],
           prereq=["functions"]),
    DIVIDER,

    section(1, "lambda — one-line anonymous functions",
        "`lambda args: expression`  — only one expression allowed, no statements."),
    *example('square = lambda x: x * x\nprint(square(5))\n\n# Equivalent to:\ndef square2(x): return x * x\nprint(square2(5))'),
    DIVIDER,

    section(2, "map(func, iterable)",
        "Apply a function to every item and return an iterator."),
    *example('nums = [1, 2, 3, 4, 5]\nprint(list(map(lambda x: x*x, nums)))\nprint(list(map(str, nums)))             # ["1","2","3","4","5"]\nprint(list(map(lambda a, b: a+b, [1,2,3], [10,20,30])))   # two iterables'),
    DIVIDER,

    section(3, "filter(func, iterable)",
        "Keep only items where the function returns truthy."),
    *example('nums = list(range(10))\nprint(list(filter(lambda x: x % 2 == 0, nums)))\nprint(list(filter(None, [0, 1, "", "hi", None, [1]])))    # None as func keeps truthy'),
    DIVIDER,

    section(4, "reduce(func, iterable[, initial])",
        "Collapse an iterable to a single value.  Lives in `functools`."),
    *example('from functools import reduce\nprint(reduce(lambda a, b: a + b, [1,2,3,4,5]))       # 15 — sum\nprint(reduce(lambda a, b: a * b, [1,2,3,4,5]))       # 120 — product\nprint(reduce(lambda a, b: max(a, b), [3,1,4,1,5,9,2,6]))  # 9'),
    DIVIDER,

    section(5, "Sorting with key — the most common lambda use",
        "`sorted(seq, key=fn)` calls `fn(item)` and sorts by the result."),
    *example('people = [("Alice", 30), ("Bob", 25), ("Cara", 28)]\nprint(sorted(people, key=lambda p: p[1]))           # by age\nprint(sorted(people, key=lambda p: -p[1]))          # by age desc\n\nwords = ["banana", "apple", "Cherry"]\nprint(sorted(words, key=str.lower))                 # case-insensitive'),

    note("Most Pythonistas prefer **comprehensions** to `map`/`filter` for readability:\n"
         "`[x*x for x in nums]` vs `list(map(lambda x: x*x, nums))`.\n\n"
         "Reserve `lambda` for tiny callbacks like `sorted(..., key=...)`."),

    tricks([
        "`operator.itemgetter(1)` is faster than `lambda x: x[1]` for sorting tuples/dicts.",
        "`operator.attrgetter(\"name\")` for objects: `sorted(people, key=attrgetter(\"name\"))`.",
        "`max(d, key=d.get)` returns the dict key with the largest value.",
        "`reduce(operator.mul, range(1, 6))` computes 5! without a recursion.",
        "Multi-key sort: `sorted(rows, key=lambda r: (r.dept, -r.salary))`.",
    ]),

    facts([
        "`lambda` comes from Alonzo Church's **lambda calculus** (1930s) — pre-computer math.",
        "Guido considered removing `lambda`, `map`, `filter`, `reduce` in Python 3. He kept the first three; `reduce` moved to `functools`.",
        "`map` and `filter` return **iterators** in Python 3 — call `list()` to materialise.",
        "A lambda's body is just **one expression** — no `if x: return y` (use ternary).",
    ]),

    pitfalls([
        "Don't assign a lambda to a name — just use `def`. PEP 8 says so.",
        "Late-binding gotcha:  `funcs = [lambda x: x + i for i in range(3)]` — all see `i=2`. Fix: `lambda x, i=i: x + i`.",
        "`reduce` with no initial on an empty iterable raises `TypeError`.",
    ]),

    *practice(
        warmup=[
            "Use `map` to convert `[\"1\",\"2\",\"3\"]` to `[1,2,3]`.",
            "Use `filter` to keep words longer than 3 in `[\"hi\",\"code\",\"go\",\"python\"]`.",
            "Use `reduce` to compute the product of `[1,2,3,4]`.",
        ],
        core=[
            "Sort `[\"banana\",\"apple\",\"Cherry\"]` by length, then alphabetically as tiebreaker.",
            "Given `people = [{'name':'A','age':30},{'name':'B','age':25}]`, sort by age.",
            "Use `max(d, key=d.get)` on `{'a':3,'b':5,'c':1}`.",
            "Rewrite `list(map(lambda x: x*x, range(5)))` as a comprehension.",
        ],
        challenge=[
            "Reduce a list of strings to a single comma-joined string. (No `\"\".join`.)",
            "Demonstrate the late-binding bug with lambdas in a loop, then fix it.",
            "Using `operator.itemgetter`, sort `[(1,3),(2,1),(3,2)]` by the second element.",
        ],
    ),
    solutions("""# Warm-up
print(list(map(int, ["1","2","3"])))
print(list(filter(lambda w: len(w) > 3, ["hi","code","go","python"])))
from functools import reduce
print(reduce(lambda a, b: a*b, [1,2,3,4]))

# Core
print(sorted(["banana","apple","Cherry"], key=lambda w: (len(w), w.lower())))

people = [{'name':'A','age':30},{'name':'B','age':25}]
print(sorted(people, key=lambda p: p['age']))

d = {'a':3,'b':5,'c':1}
print(max(d, key=d.get))

print([x*x for x in range(5)])

# Challenge
from functools import reduce
print(reduce(lambda a, b: a + "," + b, ["red","green","blue"]))

bad  = [lambda x: x + i for i in range(3)]
print([f(10) for f in bad])           # 12,12,12 — bug
good = [lambda x, i=i: x + i for i in range(3)]
print([f(10) for f in good])          # 10,11,12

from operator import itemgetter
print(sorted([(1,3),(2,1),(3,2)], key=itemgetter(1)))
"""),

    quiz([
        ("What can a lambda contain?", "A single expression — no statements."),
        ("What does `map` return in Python 3?", "An iterator — call `list()` to view."),
        ("Where does `reduce` live?", "In the `functools` module."),
        ("Preferred way: `map(lambda...)` or list-comp?", "List comprehension — usually clearer."),
    ]),

    recap([
        "`lambda` is a tiny anonymous function — useful as a `key=` or callback.",
        "`map`/`filter` return iterators; `reduce` lives in `functools`.",
        "Prefer comprehensions over `map`/`filter` for readability.",
        "Use `operator.itemgetter`/`attrgetter` for faster, cleaner sort keys.",
    ]),

    next_lesson("13", "Comprehensions"),
])


# =============================================================================
# 13 — Comprehensions
# =============================================================================
build_notebook("13_Comprehensions.ipynb", [
    banner("13", "Comprehensions",
           "Build lists, sets, dicts and generators in one beautiful line.",
           learn=[
               "List, set, dict, and generator comprehensions",
               "Filtering and nested loops inside a comprehension",
               "When a generator expression saves you memory",
               "Readability trade-offs — when NOT to use a comprehension",
           ]),
    DIVIDER,

    section(1, "Anatomy of a comprehension",
        "```\n[ expression for item in iterable if condition ]\n```\n"
        "Read left-to-right: *expression* (what), *for* (where from), *if* (filter)."),
    *example('squares     = [x*x for x in range(10)]\nevens_sq    = [x*x for x in range(10) if x % 2 == 0]\nupper_words = [w.upper() for w in ["one","two","three"]]\nprint(squares)\nprint(evens_sq)\nprint(upper_words)'),
    DIVIDER,

    section(2, "Set & dict comprehensions",
        "Same idea, different brackets."),
    *example('# Set\nprint({x % 5 for x in range(20)})\n\n# Dict\nprint({c: ord(c) for c in "abc"})\nprint({x: x*x for x in range(6)})\n\n# Invert a dict\norig = {"a": 1, "b": 2, "c": 3}\nprint({v: k for k, v in orig.items()})'),
    DIVIDER,

    section(3, "Nested loops & nested comprehensions",
        "Loops chain left-to-right (outer first)."),
    *example('# Flatten a 2-D list\nmatrix = [[1,2,3], [4,5,6], [7,8,9]]\nprint([n for row in matrix for n in row])\n\n# All (i, j) pairs where i < j\nprint([(i, j) for i in range(4) for j in range(i+1, 4)])\n\n# 2-D matrix (list of lists)\nprint([[r*c for c in range(1, 4)] for r in range(1, 4)])'),
    DIVIDER,

    section(4, "Generator expressions — `()` instead of `[]`",
        "Lazy — produces items one at a time, never builds the list.  Saves memory and CPU."),
    *example('# Genexp inside sum() — no list created!\nprint(sum(x*x for x in range(1_000_000)))\n\n# Compare memory\nimport sys\nL = [x for x in range(10_000)]      # full list\nG = (x for x in range(10_000))      # generator\nprint(sys.getsizeof(L), sys.getsizeof(G))'),
    DIVIDER,

    section(5, "Conditional expression inside",
        "Two different `if` positions — the FILTER if, and the TERNARY if."),
    *example('# Filter — at the end\nprint([x for x in range(10) if x % 2 == 0])\n\n# Ternary — inside the expression (no filter)\nprint([x if x % 2 == 0 else -x for x in range(10)])\n\n# Both — ternary expression AND filter\nprint([x if x % 2 == 0 else -x for x in range(10) if x > 3])'),

    tricks([
        "`{i: v for i, v in enumerate(seq)}` — index → value dict in one line.",
        "Flatten any nested iterable: `[x for sub in nested for x in sub]`.",
        "Transpose: `[list(col) for col in zip(*matrix)]`.",
        "`any(x>0 for x in lst)` and `all(...)` short-circuit with genexps.",
        "Wrap a comprehension in `set()` to dedupe while computing.",
    ]),

    facts([
        "List comprehensions arrived in **Python 2.0** (2000), generators in 2.2 (2001).",
        "Dict & set comprehensions arrived in **Python 2.7 / 3.0**.",
        "Comprehensions are usually **faster** than equivalent `for + append` loops.",
        "There's no \"tuple comprehension\" — `(x for x in ...)` is a generator. Use `tuple(...)` to materialise.",
    ]),

    pitfalls([
        "Don't overdo it — if you can't read it in one breath, expand to a loop.",
        "Side effects (`print`) inside a comprehension are a code smell — use a loop.",
        "Triple-nested comprehensions are usually unreadable. Break them up.",
    ]),

    *practice(
        warmup=[
            "Build a list of cubes for 1..10.",
            "Build a list of vowels in `\"Hello World\"`.",
            "Build a dict mapping 1..5 to their squares.",
        ],
        core=[
            "Flatten `[[1,2],[3,4],[5,6]]` with a comprehension.",
            "From `\"Hello World\"`, build a list of uppercase-only letters.",
            "Build `{n: n%2==0 for n in range(10)}` — a number → is-even dict.",
            "Use a comprehension + `zip` to make a dict from `keys = [\"a\",\"b\",\"c\"]` and `values = [1,2,3]`.",
        ],
        challenge=[
            "Build a dict mapping each word in a sentence to its length, ignoring duplicates.",
            "Transpose a 3×3 matrix using a comprehension.",
            "Using a generator expression and `sum`, compute the sum of squares of all multiples of 3 below 1000.",
            "Pascal's triangle (first 5 rows) using nested comprehensions.",
        ],
    ),
    solutions("""# Warm-up
print([i**3 for i in range(1, 11)])
print([c for c in "Hello World" if c.lower() in "aeiou"])
print({i: i*i for i in range(1, 6)})

# Core
m = [[1,2],[3,4],[5,6]]
print([x for row in m for x in row])

print([c for c in "Hello World" if c.isupper()])

print({n: n%2==0 for n in range(10)})

keys, values = ["a","b","c"], [1,2,3]
print({k: v for k, v in zip(keys, values)})

# Challenge
sentence = "the quick brown fox jumps over the lazy dog"
print({w: len(w) for w in sentence.split()})

m = [[1,2,3],[4,5,6],[7,8,9]]
print([[row[i] for row in m] for i in range(3)])

print(sum(x*x for x in range(3, 1000, 3)))

from math import comb
print([[comb(n, k) for k in range(n+1)] for n in range(5)])
"""),

    quiz([
        ("Difference between `[...]` and `(...)` comprehensions?", "List is eager; generator is lazy."),
        ("Can a comprehension have multiple `for`?", "Yes — outer-to-inner left-to-right."),
        ("Where does the `if` go for filtering?", "At the end, after the `for`."),
        ("Why use a generator expression?", "Memory: it doesn't build the full list."),
    ]),

    recap([
        "Comprehensions are concise *and* fast — Python's signature feature.",
        "List `[...]`, set `{...}`, dict `{k:v ...}`, generator `(...)`.",
        "Filter with `if` at the end; transform with a ternary in the expression.",
        "Use a genexp when the result feeds into `sum`, `any`, `all`, `min`, `max`.",
    ]),

    next_lesson("14", "Modules and Packages"),
])


# =============================================================================
# 14 — Modules & Packages
# =============================================================================
build_notebook("14_Modules_and_Packages.ipynb", [
    banner("14", "Modules and Packages",
           "Organize, reuse, and import code — yours and the world's.",
           learn=[
               "What modules and packages are, and how `import` finds them",
               "All the `import` flavors (and which to prefer)",
               "A tour of the most useful standard library modules",
               "How to write your own module and install third-party ones with `pip`",
           ]),
    DIVIDER,

    section(1, "What is a module?",
        "A **module** is just a `.py` file.  A **package** is a folder of modules "
        "(historically with an `__init__.py`).  `import` loads and runs the file once "
        "and caches it in `sys.modules`."),
    *example('import math\nprint(math.pi, math.sqrt(2))\nprint(math.__file__)        # where this module lives'),
    DIVIDER,

    section(2, "Import flavors",
        "| Form                              | Use when |\n"
        "|-----------------------------------|----------|\n"
        "| `import math`                     | always preferred — namespaced |\n"
        "| `from math import sqrt, pi`       | you use these a lot |\n"
        "| `from math import sqrt as s`      | rename to avoid clash |\n"
        "| `import numpy as np`              | community convention |\n"
        "| `from math import *`              | AVOID — pollutes namespace |"),
    *example('from math import sqrt, pi\nprint(sqrt(2), pi)\n\nimport datetime as dt\nprint(dt.date.today())'),
    DIVIDER,

    section(3, "Standard library — top 10 you'll use",
        "| Module        | What it gives you |\n"
        "|---------------|-------------------|\n"
        "| `math`        | sqrt, sin, log, pi, … |\n"
        "| `random`      | randint, choice, shuffle, sample |\n"
        "| `datetime`    | dates, times, deltas |\n"
        "| `pathlib`     | modern file paths |\n"
        "| `os` / `sys`  | OS interaction, args, env |\n"
        "| `json`        | parse / write JSON |\n"
        "| `re`          | regular expressions |\n"
        "| `collections` | Counter, defaultdict, deque, namedtuple |\n"
        "| `itertools`   | clever iteration tools |\n"
        "| `functools`   | reduce, lru_cache, partial, wraps |"),
    *example('import random\nrandom.seed(42)                # reproducible\nprint(random.randint(1, 6))\nprint(random.choice(["rock","paper","scissors"]))\nprint(random.sample(range(100), 5))\n\nfrom datetime import date, timedelta\ntoday = date.today()\nprint(today, today + timedelta(days=7))'),
    *example('from collections import Counter, defaultdict, deque\nprint(Counter("banana"))\n\ndd = defaultdict(list)\ndd["fruits"].append("apple")\ndd["fruits"].append("pear")\nprint(dict(dd))\n\nq = deque([1,2,3])\nq.appendleft(0); q.append(4)\nprint(q)         # deque([0, 1, 2, 3, 4]) — O(1) at both ends!'),
    *example('import itertools as it\nprint(list(it.permutations([1,2,3])))\nprint(list(it.combinations([1,2,3,4], 2)))\nprint(list(it.product([0,1], repeat=3)))\nprint(list(it.chain([1,2], [3,4], [5])))\nprint(list(it.accumulate([1,2,3,4])))   # running sum'),
    *example('import json\ndata = {"name": "Alice", "scores": [90, 85]}\ns = json.dumps(data, indent=2)\nprint(s)\nprint(json.loads(s))'),
    DIVIDER,

    section(4, "Your own module",
        "Create `mytools.py` next to this notebook:\n\n"
        "```python\n# mytools.py\ndef greet(name): return f\"Hi {name}\"\n```\n\n"
        "Then in your notebook:\n\n"
        "```python\nfrom mytools import greet\nprint(greet(\"Sam\"))\n```\n\n"
        "The special variable `__name__` is `\"__main__\"` when a file runs directly, else the module name. "
        "That's why you'll see:\n\n"
        "```python\nif __name__ == \"__main__\":\n    main()\n```"),
    DIVIDER,

    section(5, "Third-party packages with `pip`",
        "Open a terminal in VS Code (`Ctrl+~`) and run:\n\n"
        "```\npip install requests\npip install pandas\npip install rich\n```\n\n"
        "Then import them like any module.  PyPI (pypi.org) has 500 000+ packages."),

    tricks([
        "`from collections import deque` for fast FIFO/LIFO — O(1) at both ends.",
        "`itertools.islice(gen, 10)` takes the first 10 items lazily.",
        "`functools.lru_cache` memoizes function results — huge for recursion.",
        "`random.seed(n)` makes random reproducible — invaluable for tests.",
        "`pathlib.Path(__file__).parent` — directory of the current script.",
        "`json.dumps(obj, indent=2, default=str)` handles dates and other 'not-quite-JSON' types.",
    ]),

    facts([
        "Python's standard library is famously \"batteries included\" — most tasks don't need extra installs.",
        "`pip` originally stood for \"Pip Installs Packages\" (recursive joke).",
        "`itertools` was inspired by the SML and Haskell standard libraries.",
        "`__init__.py` is no longer strictly required for packages since Python 3.3 (namespace packages).",
    ]),

    pitfalls([
        "`from module import *` pollutes your namespace and hides bugs.",
        "Circular imports — module A imports B which imports A — break things. Restructure.",
        "Naming your file `random.py` shadows the standard library `random` module — confusing crashes follow.",
    ]),

    *practice(
        warmup=[
            "Use `math.sqrt` to compute the square root of 2.",
            "Use `random.choice` to pick a winner from `[\"Ann\",\"Bob\",\"Cara\"]`.",
            "Print today's date using `datetime`.",
        ],
        core=[
            "Use `random` to simulate flipping a coin 1000 times; print the % heads.",
            "Use `math.log` to compute log base 2 of 1024.",
            "Use `datetime` to compute the number of days until New Year 2027.",
            "Use `Counter` to find the most common letter in `\"abracadabra\"`.",
        ],
        challenge=[
            "Use `itertools.combinations` to print all 2-element subsets of `[1,2,3,4]`.",
            "Use `json` to dump a dict to a file, then load it back and verify equality.",
            "Use `pathlib` to list all `.ipynb` files in the current folder.",
            "Use `functools.lru_cache` to make `fib(100)` instant.",
        ],
    ),
    solutions("""# Warm-up
import math, random
from datetime import date
print(math.sqrt(2))
random.seed(0); print(random.choice(["Ann","Bob","Cara"]))
print(date.today())

# Core
flips = [random.choice("HT") for _ in range(1000)]
print(flips.count("H") / 10, "% heads")

print(math.log(1024, 2))

from datetime import date
print((date(2027, 1, 1) - date.today()).days)

from collections import Counter
print(Counter("abracadabra").most_common(1))

# Challenge
from itertools import combinations
print(list(combinations([1,2,3,4], 2)))

import json, tempfile, pathlib
d = {"x": 1, "y": [2, 3]}
p = pathlib.Path(tempfile.gettempdir(), "demo.json")
p.write_text(json.dumps(d))
print(d == json.loads(p.read_text()))

from pathlib import Path
print(sorted(Path.cwd().glob("*.ipynb"))[:5])

from functools import lru_cache
@lru_cache
def fib(n): return n if n < 2 else fib(n-1) + fib(n-2)
print(fib(100))
"""),

    quiz([
        ("What is `import` actually doing?", "Loading & running a module file once, caching it in `sys.modules`."),
        ("Difference between a module and a package?", "Module = a `.py` file; package = a folder of modules."),
        ("Why avoid `from x import *`?", "It pollutes the namespace and hides where names come from."),
        ("Where does `pip` get packages?", "From PyPI (pypi.org)."),
    ]),

    recap([
        "`import module` is the safest, most readable form.",
        "Standard library = 80 % of what you need: `math`, `random`, `datetime`, `pathlib`, `json`, `collections`, `itertools`, `functools`, `re`.",
        "`pip install <name>` brings the rest from PyPI.",
        "Use `if __name__ == \"__main__\":` to guard script entry points.",
    ]),

    next_lesson("15", "File Handling"),
])


# =============================================================================
# 15 — File Handling
# =============================================================================
build_notebook("15_File_Handling.ipynb", [
    banner("15", "File Handling",
           "Read, write, and manage files safely.",
           learn=[
               "Open files with `with` so they close automatically",
               "Read whole files vs line-by-line (memory friendly)",
               "Write, append, and binary modes",
               "Modern paths with `pathlib`",
           ]),
    DIVIDER,

    section(1, "Open and close — always use `with`",
        "`with open(...)` is a *context manager*: it auto-closes the file even if an error happens.\n\n"
        "| Mode  | Means |\n"
        "|-------|-------|\n"
        "| `r`   | read (default), error if missing |\n"
        "| `w`   | write — **truncates** existing file! |\n"
        "| `a`   | append |\n"
        "| `r+`  | read + write |\n"
        "| `b`   | binary (combine: `rb`, `wb`) |\n"
        "| `x`   | exclusive create (fails if exists) |"),
    DIVIDER,

    section(2, "Writing",
        "Always pass `encoding=\"utf-8\"` to avoid OS-dependent surprises."),
    *example('with open("demo.txt", "w", encoding="utf-8") as f:\n    f.write("Hello file!\\n")\n    f.write("Line 2\\n")\n    f.writelines(["Line 3\\n", "Line 4\\n"])\nprint("done")'),
    DIVIDER,

    section(3, "Reading",
        "Three ways: all at once, all-as-lines, or stream line-by-line."),
    *example('# Read the whole thing\nwith open("demo.txt", encoding="utf-8") as f:\n    text = f.read()\nprint(repr(text))\n\n# As a list of lines\nwith open("demo.txt", encoding="utf-8") as f:\n    print(f.readlines())\n\n# Stream — works on huge files\nwith open("demo.txt", encoding="utf-8") as f:\n    for line in f:\n        print(line.rstrip())'),
    DIVIDER,

    section(4, "Append",
        "Opens for writing without truncating."),
    *example('with open("demo.txt", "a", encoding="utf-8") as f:\n    f.write("Appended line\\n")\n\nprint(open("demo.txt", encoding="utf-8").read())'),
    DIVIDER,

    section(5, "JSON & CSV — common formats",
        "Round-trip your data."),
    *example('import json\ndata = {"users": [{"name": "Alice"}, {"name": "Bob"}]}\nwith open("data.json", "w", encoding="utf-8") as f:\n    json.dump(data, f, indent=2)\nwith open("data.json", encoding="utf-8") as f:\n    print(json.load(f))'),
    *example('import csv\nrows = [["name", "age"], ["Alice", 30], ["Bob", 25]]\nwith open("people.csv", "w", newline="", encoding="utf-8") as f:\n    csv.writer(f).writerows(rows)\n\nwith open("people.csv", encoding="utf-8") as f:\n    for row in csv.DictReader(f):\n        print(row)'),
    DIVIDER,

    section(6, "Modern paths — `pathlib`",
        "Object-oriented, cross-platform paths.  Prefer it over `os.path`."),
    *example('from pathlib import Path\n\np = Path("demo.txt")\nprint(p.exists(), p.is_file(), p.stat().st_size, "bytes")\nprint("absolute:", p.resolve())\nprint("parent  :", p.parent)\nprint("suffix  :", p.suffix)\n\n# read & write helpers\np.write_text("rewritten by pathlib\\n", encoding="utf-8")\nprint(p.read_text(encoding="utf-8"))'),

    tricks([
        "`for line in f:` is the **memory-efficient** way to read big files.",
        "Strip trailing newline with `line.rstrip(\"\\n\")` or `line.rstrip()` for any whitespace.",
        "Use `pathlib.Path(...).read_text()` / `.write_text()` for one-shot reads.",
        "`Path(\"data\").mkdir(parents=True, exist_ok=True)` — safe mkdir.",
        "`Path.cwd()` is the current working directory; `Path.home()` is the user's home.",
        "`pathlib`'s `/` operator joins paths: `Path(\"a\") / \"b\" / \"c.txt\"`.",
    ]),

    facts([
        "On Windows, default encoding is often **cp1252** — explicitly using `utf-8` saves headaches.",
        "Opening with `w` **silently destroys** the existing file content.",
        "`pathlib` was added in Python 3.4; it's now the recommended path library.",
        "`json.dumps(..., default=str)` lets you serialise dates and other non-JSON types.",
    ]),

    pitfalls([
        "Forgetting `with` → files stay open until garbage collected — flaky on Windows.",
        "Reading huge files with `.read()` loads everything into memory.",
        "Writing CSV without `newline=\"\"` produces blank lines on Windows.",
        "Mixing `os.path` and `pathlib` in the same code → pick one (prefer `pathlib`).",
    ]),

    *practice(
        warmup=[
            "Write `\"Hello, file!\"` to `hello.txt`.",
            "Read it back and print.",
            "Count the number of lines in `demo.txt`.",
        ],
        core=[
            "Write the names `[\"Ann\",\"Bob\",\"Cara\",\"Dan\",\"Eve\"]` to `names.txt`, one per line, then read into a list.",
            "Append `\"Frank\"` to that file without truncating.",
            "Save a dict of your favorite books to `books.json` and reload it.",
            "Use `pathlib` to print the size in KB of every `.ipynb` in this folder.",
        ],
        challenge=[
            "Read `demo.txt` and write a new file `demo_upper.txt` with each line uppercased.",
            "Read `people.csv` and compute the average age.",
            "Build a tiny CLI: read `numbers.txt` (one number per line) and print the sum.",
            "Use `with` to open TWO files at once and copy contents from one to the other.",
        ],
    ),
    solutions("""# Warm-up
from pathlib import Path
Path("hello.txt").write_text("Hello, file!", encoding="utf-8")
print(Path("hello.txt").read_text(encoding="utf-8"))

with open("demo.txt", encoding="utf-8") as f:
    print(sum(1 for _ in f))

# Core
names = ["Ann","Bob","Cara","Dan","Eve"]
Path("names.txt").write_text("\\n".join(names), encoding="utf-8")
print(Path("names.txt").read_text(encoding="utf-8").splitlines())

with open("names.txt", "a", encoding="utf-8") as f:
    f.write("\\nFrank")

import json
books = {"fiction": ["1984","Dune"], "tech": ["SICP"]}
Path("books.json").write_text(json.dumps(books, indent=2))
print(json.loads(Path("books.json").read_text()))

for p in Path.cwd().glob("*.ipynb"):
    print(f"{p.name:40s} {p.stat().st_size/1024:6.1f} KB")

# Challenge
with open("demo.txt", encoding="utf-8") as src, open("demo_upper.txt", "w", encoding="utf-8") as dst:
    for line in src:
        dst.write(line.upper())

import csv
with open("people.csv", encoding="utf-8") as f:
    ages = [int(r["age"]) for r in csv.DictReader(f)]
print(sum(ages) / len(ages))

with open("numbers.txt", "w") as f:
    f.write("1\\n2\\n3\\n4\\n5")
print(sum(int(x) for x in open("numbers.txt")))

with open("hello.txt") as src, open("hello_copy.txt", "w") as dst:
    dst.write(src.read())
"""),

    quiz([
        ("Why use `with open(...)`?", "It auto-closes the file even if an exception is raised."),
        ("Which mode wipes the file on open?", "`w` (write) — also `w+`. Use `a` to append safely."),
        ("Which encoding should you specify on Windows?", "`utf-8` — to avoid OS-default surprises."),
        ("Modern alternative to `os.path`?", "`pathlib.Path`."),
    ]),

    recap([
        "Always open with `with open(...)` + `encoding=\"utf-8\"`.",
        "Modes: `r`/`w`/`a` (text) + `b` for binary; `w` truncates!",
        "Stream line-by-line for huge files; `.read()` for small ones.",
        "Prefer `pathlib.Path` for path ops.",
    ]),

    next_lesson("16", "Exception Handling"),
])


# =============================================================================
# 16 — Exception Handling
# =============================================================================
build_notebook("16_Exception_Handling.ipynb", [
    banner("16", "Exception Handling",
           "Make your code robust — without hiding bugs.",
           learn=[
               "`try`, `except`, `else`, `finally`",
               "The common built-in exceptions you'll meet",
               "Raising your own exceptions; creating custom exception classes",
               "EAFP vs LBYL, and when each is right",
           ]),
    DIVIDER,

    section(1, "The full anatomy",
        "```python\ntry:\n    risky()\nexcept ValueError as e:\n    handle(e)\nexcept (KeyError, IndexError):\n    handle_missing()\nelse:\n    print(\"ran without error\")\nfinally:\n    cleanup()\n```\n\n"
        "- `else` runs if NO exception was raised.\n"
        "- `finally` ALWAYS runs — perfect for cleanup."),
    *example('try:\n    x = int("123")\nexcept ValueError as e:\n    print("bad:", e)\nelse:\n    print("ok, got", x)\nfinally:\n    print("always")'),
    DIVIDER,

    section(2, "Common built-in exceptions",
        "| Exception            | Triggered by |\n"
        "|----------------------|--------------|\n"
        "| `ValueError`         | right type, wrong value (`int(\"x\")`) |\n"
        "| `TypeError`          | wrong type (`len(5)`) |\n"
        "| `KeyError`           | missing dict key |\n"
        "| `IndexError`         | list index out of range |\n"
        "| `ZeroDivisionError`  | `5 / 0` |\n"
        "| `FileNotFoundError`  | open missing file |\n"
        "| `AttributeError`     | `obj.no_such_attr` |\n"
        "| `ImportError`        | bad import |\n"
        "| `KeyboardInterrupt`  | Ctrl-C |"),
    *example('cases = [\n    lambda: int("x"),\n    lambda: len(5),\n    lambda: {"a":1}["b"],\n    lambda: [1,2][9],\n    lambda: 1/0,\n]\nfor f in cases:\n    try: f()\n    except Exception as e:\n        print(type(e).__name__, "-", e)'),
    DIVIDER,

    section(3, "Raising exceptions",
        "Use `raise` with an exception class — typically `ValueError` or `TypeError`."),
    *example('def set_age(a):\n    if not isinstance(a, int):\n        raise TypeError(f"age must be int, got {type(a).__name__}")\n    if a < 0:\n        raise ValueError(f"age cannot be negative: {a}")\n    return a\n\ntry: set_age(-5)\nexcept ValueError as e: print("caught:", e)'),
    DIVIDER,

    section(4, "Custom exception classes",
        "Subclass `Exception` (never `BaseException` directly)."),
    *example('class InsufficientFunds(Exception):\n    """Raised when a withdrawal exceeds balance."""\n\ndef withdraw(balance, amount):\n    if amount > balance:\n        raise InsufficientFunds(f"need {amount}, have {balance}")\n    return balance - amount\n\ntry: withdraw(50, 100)\nexcept InsufficientFunds as e: print("oops:", e)'),
    DIVIDER,

    section(5, "Re-raise & exception chaining",
        "`raise` (no args) re-raises the current exception. `raise X from Y` chains causes."),
    *example('def parse(s):\n    try:\n        return int(s)\n    except ValueError as e:\n        raise ValueError(f"not a number: {s!r}") from e\n\ntry: parse("oops")\nexcept ValueError as e:\n    print(e)\n    print("caused by:", e.__cause__)'),

    note("**EAFP** — \"Easier to Ask Forgiveness than Permission\". "
         "Try it; handle the error if it fails. This is the Pythonic style.\n\n"
         "**LBYL** — \"Look Before You Leap\". Check before acting. "
         "Useful when checks are cheap and exceptions are common."),

    tricks([
        "`except Exception as e:` (NOT bare `except:`) — preserves `KeyboardInterrupt`/`SystemExit`.",
        "`logging.exception(\"msg\")` logs the full traceback. Better than `print`.",
        "Use `contextlib.suppress(FileNotFoundError):` to ignore a specific error silently.",
        "`assert condition, \"message\"` — quick check; disabled with `python -O`.",
        "Catch the most-specific exception first; `Exception` last as a safety net.",
    ]),

    facts([
        "Exceptions in Python are **free** when nothing goes wrong — no perf penalty for the `try`.",
        "Exceptions inherit from `BaseException`; user exceptions should inherit from `Exception`.",
        "`finally` runs even on `return` from inside `try`.",
        "Python 3.11 added **exception groups** (`except*`) for concurrent code.",
    ]),

    pitfalls([
        "Bare `except:` catches `KeyboardInterrupt` — you can't Ctrl-C out. Don't.",
        "Catching too broad (`Exception`) and ignoring → silent bugs. Log it at least.",
        "Don't use exceptions for normal control flow (other than EAFP patterns).",
        "Don't put unrelated lines inside one `try` — the wrong one might raise.",
    ]),

    *practice(
        warmup=[
            "Write `safe_int(s)` returning `None` if `s` isn't a valid integer.",
            "Catch a `ZeroDivisionError` and print a friendly message.",
            "Try to open `\"nope.txt\"` and handle `FileNotFoundError`.",
        ],
        core=[
            "Loop asking the user for an integer; only break when they give a valid one.",
            "Write `safe_div(a, b)` returning `None` on division by zero.",
            "Define a custom exception `NegativeNumberError` and raise it from a `sqrt(x)` function.",
            "Wrap a `KeyError` inside a `ValueError` with `raise ... from e`.",
        ],
        challenge=[
            "Write a `retry(fn, n)` that calls `fn()` up to `n` times, returning the first success.",
            "Open a file inside `try`; ensure it closes in `finally` (without `with`).",
            "Catch BOTH `ValueError` and `KeyError` in one `except` clause.",
            "Use `assert` to validate that a function argument is a non-empty list.",
        ],
    ),
    solutions("""# Warm-up
def safe_int(s):
    try: return int(s)
    except ValueError: return None

try: 1 / 0
except ZeroDivisionError: print("nope, can't divide by zero")

try: open("nope.txt")
except FileNotFoundError: print("missing file")

# Core
while True:
    try:
        n = int(input("int? "))
        break
    except ValueError:
        print("try again")

def safe_div(a, b):
    try: return a / b
    except ZeroDivisionError: return None

class NegativeNumberError(Exception): pass
import math
def sqrt(x):
    if x < 0: raise NegativeNumberError(x)
    return math.sqrt(x)

def get_user(users, name):
    try:
        return users[name]
    except KeyError as e:
        raise ValueError(f"unknown user {name!r}") from e

# Challenge
def retry(fn, n):
    for i in range(n):
        try: return fn()
        except Exception as e:
            print(f"attempt {i+1} failed: {e}")
    raise RuntimeError("all retries failed")

f = None
try:
    f = open("demo.txt")
    print(f.readline())
finally:
    if f: f.close()

try: int(None)
except (ValueError, KeyError, TypeError) as e:
    print(type(e).__name__, e)

def first(lst):
    assert isinstance(lst, list) and lst, "expected non-empty list"
    return lst[0]
"""),

    quiz([
        ("What is `finally` for?", "Cleanup code that must run no matter what."),
        ("Why avoid bare `except:`?", "It catches `KeyboardInterrupt` and `SystemExit` too — hides real bugs."),
        ("What's EAFP?", "\"Easier to Ask Forgiveness than Permission\" — try and handle."),
        ("How to chain exceptions?", "`raise NewError(...) from original`."),
    ]),

    recap([
        "`try / except / else / finally` covers every flow.",
        "Catch SPECIFIC exceptions; log the rest.",
        "Use `raise` (and chaining `from`) to surface meaningful errors.",
        "Custom exceptions help callers handle YOUR errors precisely.",
    ]),

    next_lesson("17", "OOP Basics"),
])


# =============================================================================
# 17 — OOP Basics
# =============================================================================
build_notebook("17_OOP_Basics.ipynb", [
    banner("17", "OOP Basics",
           "Classes & objects — bundle data with the behavior that uses it.",
           learn=[
               "Define a class, create instances, and use `self`",
               "Instance vs class attributes",
               "Common dunder (magic) methods — `__init__`, `__repr__`, `__str__`, `__eq__`",
               "`@classmethod` and `@staticmethod`",
           ],
           prereq=["functions"]),
    DIVIDER,

    section(1, "Your first class",
        "A class is a **blueprint**.  An instance is a **thing** built from it.\n"
        "`self` is the first argument of every method — the instance itself."),
    *example('class Dog:\n    species = "Canis familiaris"           # CLASS attribute — shared\n\n    def __init__(self, name, age):         # constructor\n        self.name = name                    # INSTANCE attribute\n        self.age = age\n\n    def bark(self):\n        return f"{self.name} says woof!"\n\nrex = Dog("Rex", 3)\nbuddy = Dog("Buddy", 5)\nprint(rex.bark())\nprint(buddy.bark())\nprint(Dog.species, rex.species)'),
    DIVIDER,

    section(2, "Instance vs class attributes",
        "Class attributes belong to the class — shared by every instance.  "
        "Instance attributes belong to one instance only.\n\n"
        "⚠️ Mutating a class attribute through `self` creates a *new* instance attribute."),
    *example('class Counter:\n    count = 0                  # class attr\n\n    def increment(self):\n        self.count += 1        # creates an INSTANCE attr — shadows class attr\n\na = Counter(); b = Counter()\na.increment(); a.increment()\nprint("a.count =", a.count, " b.count =", b.count, " Counter.count =", Counter.count)'),
    DIVIDER,

    section(3, "Useful dunder methods",
        "| Dunder    | Use |\n"
        "|-----------|-----|\n"
        "| `__init__`  | construct instance |\n"
        "| `__repr__`  | unambiguous text for devs |\n"
        "| `__str__`   | nice text for users |\n"
        "| `__len__`   | enables `len(obj)` |\n"
        "| `__eq__`    | enables `==` |\n"
        "| `__lt__`    | enables `<`, sort |\n"
        "| `__add__`   | enables `+` (operator overload) |"),
    *example('class Money:\n    def __init__(self, amount, currency="USD"):\n        self.amount, self.currency = amount, currency\n\n    def __repr__(self):\n        return f"Money({self.amount}, {self.currency!r})"\n\n    def __str__(self):\n        return f"{self.amount:.2f} {self.currency}"\n\n    def __eq__(self, other):\n        return isinstance(other, Money) and (self.amount, self.currency) == (other.amount, other.currency)\n\n    def __add__(self, other):\n        if self.currency != other.currency:\n            raise ValueError("currency mismatch")\n        return Money(self.amount + other.amount, self.currency)\n\na, b = Money(10), Money(25)\nprint(a, repr(a))\nprint(a + b)\nprint(Money(10) == Money(10))'),
    DIVIDER,

    section(4, "`@classmethod` & `@staticmethod`",
        "`@classmethod` receives the class as first arg (`cls`).  \n"
        "`@staticmethod` receives nothing special — like a normal function namespaced inside the class."),
    *example('class Date:\n    def __init__(self, y, m, d):\n        self.y, self.m, self.d = y, m, d\n\n    @classmethod\n    def from_iso(cls, s):\n        y, m, d = map(int, s.split("-"))\n        return cls(y, m, d)\n\n    @staticmethod\n    def is_leap(year):\n        return (year % 4 == 0 and year % 100 != 0) or year % 400 == 0\n\n    def __repr__(self):\n        return f"Date({self.y}, {self.m}, {self.d})"\n\nprint(Date.from_iso("2026-06-04"))\nprint(Date.is_leap(2024), Date.is_leap(2023))'),

    tricks([
        "Always define `__repr__` — it makes debugging joyful.",
        "`@dataclass` (lesson 18) auto-generates `__init__`, `__repr__`, `__eq__` for you.",
        "`__slots__ = (\"x\", \"y\")` removes the per-instance `__dict__` — saves memory.",
        "`obj.__dict__` shows all instance attributes as a dict.",
        "`isinstance(x, MyClass)` is the Pythonic type check.",
    ]),

    facts([
        "Everything in Python is an object — even classes themselves (instances of `type`).",
        "`__init__` is **not** a constructor — `__new__` is.  `__init__` just initialises.",
        "If you define `__eq__`, set `__hash__ = None` (or define one) to keep hashing sane.",
        "Python has no `private` keyword — `_name` is a *convention* meaning \"please don't touch\".",
    ]),

    pitfalls([
        "Forgetting `self` as first parameter → `TypeError: missing 1 required positional argument`.",
        "Using a **mutable** class attribute (e.g. `items = []`) — all instances share it!",
        "Returning from `__init__` is meaningless; it must implicitly return `None`.",
    ]),

    *practice(
        warmup=[
            "Create a `Circle` class with `radius`; add `area()` and `circumference()` methods.",
            "Create a `Person` class with `name` and `age`; print them via `__str__`.",
            "Add a class attribute `kingdom = \"Animalia\"` to a `Dog` class.",
        ],
        core=[
            "Create a `BankAccount` with `deposit`, `withdraw`, and a read-only `balance`.",
            "Create a `Book(title, author, pages)`; implement `__repr__` and `__len__` (returns pages).",
            "Create a `Vector2D(x, y)` supporting `+`, `-`, and `==`.",
            "Add a `@classmethod` `Date.today()` to build today's date.",
        ],
        challenge=[
            "Implement `Rectangle(w, h)` with `area`, `perimeter`, and `__lt__` comparing by area — then sort a list.",
            "Implement a `Stack` class with `push`, `pop`, `peek`, `__len__`, and `__bool__`.",
            "Add `__slots__` to a class and confirm `obj.__dict__` no longer exists.",
            "Build a `Temperature` class storing celsius, with a `@classmethod from_fahrenheit` constructor.",
        ],
    ),
    solutions("""# Warm-up
import math

class Circle:
    def __init__(self, r): self.r = r
    def area(self): return math.pi * self.r ** 2
    def circumference(self): return 2 * math.pi * self.r

class Person:
    def __init__(self, name, age):
        self.name, self.age = name, age
    def __str__(self):
        return f"{self.name}, {self.age}"

class Dog:
    kingdom = "Animalia"

# Core
class BankAccount:
    def __init__(self, bal=0):
        self._balance = bal
    @property
    def balance(self): return self._balance
    def deposit(self, x): self._balance += x
    def withdraw(self, x):
        if x > self._balance: raise ValueError("insufficient")
        self._balance -= x

class Book:
    def __init__(self, title, author, pages):
        self.title, self.author, self.pages = title, author, pages
    def __repr__(self):
        return f"Book({self.title!r}, {self.author!r}, {self.pages})"
    def __len__(self): return self.pages

class Vector2D:
    def __init__(self, x, y): self.x, self.y = x, y
    def __add__(self, o): return Vector2D(self.x+o.x, self.y+o.y)
    def __sub__(self, o): return Vector2D(self.x-o.x, self.y-o.y)
    def __eq__(self, o): return (self.x, self.y) == (o.x, o.y)
    def __repr__(self): return f"V({self.x},{self.y})"

from datetime import date as _date
class Date:
    def __init__(self, y, m, d): self.y, self.m, self.d = y, m, d
    @classmethod
    def today(cls):
        t = _date.today()
        return cls(t.year, t.month, t.day)
    def __repr__(self): return f"Date({self.y},{self.m},{self.d})"

# Challenge
class Rectangle:
    def __init__(self, w, h): self.w, self.h = w, h
    def area(self): return self.w * self.h
    def perimeter(self): return 2*(self.w + self.h)
    def __lt__(self, o): return self.area() < o.area()

class Stack:
    def __init__(self): self._items = []
    def push(self, x): self._items.append(x)
    def pop(self): return self._items.pop()
    def peek(self): return self._items[-1]
    def __len__(self): return len(self._items)
    def __bool__(self): return bool(self._items)

class Slim:
    __slots__ = ("x",)
    def __init__(self, x): self.x = x

class Temperature:
    def __init__(self, celsius): self.c = celsius
    @classmethod
    def from_fahrenheit(cls, f): return cls((f - 32) * 5/9)
"""),

    quiz([
        ("What is `self`?", "The current instance — automatically passed as first arg of methods."),
        ("Difference: class attribute vs instance attribute?", "Class attr is shared by all instances; instance attr belongs to one."),
        ("What's `__repr__` for?", "An unambiguous, developer-friendly string for debugging/inspection."),
        ("When to use `@classmethod`?", "Alternative constructors and class-level behavior — receives `cls`."),
    ]),

    recap([
        "Classes bundle data + behavior; instances are created with `Class(args)`.",
        "Class attrs are shared; instance attrs are per-object.",
        "Dunders let your objects work with Python's built-in syntax (`+`, `len`, `==`, sort).",
        "Use `@classmethod` for alternative constructors; `@staticmethod` for utility functions in a namespace.",
    ]),

    next_lesson("18", "OOP Inheritance Polymorphism"),
])


# =============================================================================
# 18 — Inheritance, Polymorphism & Encapsulation
# =============================================================================
build_notebook("18_OOP_Inheritance_Polymorphism.ipynb", [
    banner("18", "Inheritance, Polymorphism and Encapsulation",
           "Reuse code, swap behavior, hide details — the three OOP pillars.",
           learn=[
               "Single, multiple, and abstract inheritance",
               "Polymorphism via method overriding and duck typing",
               "Encapsulation conventions: `name`, `_name`, `__name`",
               "Modern Python helpers: `@property`, `@dataclass`, `abc`",
           ],
           prereq=["OOP basics"]),
    DIVIDER,

    section(1, "Inheritance — reuse and extend",
        "A subclass inherits everything from its parent and may override or add."),
    *example('class Animal:\n    def __init__(self, name): self.name = name\n    def speak(self): return "some sound"\n\nclass Dog(Animal):\n    def speak(self): return f"{self.name} says woof"   # override\n\nclass Puppy(Dog):\n    def speak(self): return f"{self.name} says yip"\n\nfor a in [Animal("X"), Dog("Rex"), Puppy("Tiny")]:\n    print(a.speak())'),
    DIVIDER,

    section(2, "`super()` — call the parent",
        "Most often used in `__init__` to extend the parent's setup."),
    *example('class Vehicle:\n    def __init__(self, brand):\n        self.brand = brand\n    def info(self):\n        return f"Vehicle: {self.brand}"\n\nclass Car(Vehicle):\n    def __init__(self, brand, model):\n        super().__init__(brand)\n        self.model = model\n    def info(self):\n        return f"{super().info()}, model {self.model}"\n\nprint(Car("Toyota", "Corolla").info())'),
    DIVIDER,

    section(3, "Polymorphism & duck typing",
        "Same method name → different behavior across types.  Python doesn't require a shared "
        "base class — if it walks and quacks like a duck…"),
    *example('class Cat:\n    def speak(self): return "meow"\nclass Cow:\n    def speak(self): return "moo"\nclass Robot:\n    def speak(self): return "beep"\n\nfor x in (Cat(), Cow(), Robot()):\n    print(x.speak())     # works — they all have .speak()'),
    DIVIDER,

    section(4, "Encapsulation — name conventions",
        "Python has **no real `private`**, only conventions:\n"
        "- `name`   → public.\n"
        "- `_name`  → \"protected\" — implementation detail, don't touch.\n"
        "- `__name` → name-mangled (becomes `_ClassName__name`) to avoid subclass clashes."),
    *example('class Wallet:\n    def __init__(self, amount):\n        self._amount = amount       # internal\n        self.__secret = "PIN"        # name-mangled\n\nw = Wallet(100)\nprint(w._amount)\n# print(w.__secret)   # AttributeError\nprint(w._Wallet__secret)  # mangled name'),
    DIVIDER,

    section(5, "`@property` — managed attributes",
        "Expose a method as if it were an attribute — `t.celsius` instead of `t.get_celsius()`."),
    *example('class Temperature:\n    def __init__(self, celsius=0): self._c = celsius\n\n    @property\n    def celsius(self): return self._c\n\n    @celsius.setter\n    def celsius(self, v):\n        if v < -273.15: raise ValueError("below absolute zero")\n        self._c = v\n\n    @property\n    def fahrenheit(self): return self._c * 9/5 + 32\n\nt = Temperature(); t.celsius = 25\nprint(t.celsius, t.fahrenheit)\n# t.celsius = -300   # raises'),
    DIVIDER,

    section(6, "Multiple inheritance & MRO",
        "Python allows multiple base classes.  Method resolution uses the **MRO** (C3 linearisation)."),
    *example('class A:\n    def go(self): print("A")\nclass B(A):\n    def go(self): print("B"); super().go()\nclass C(A):\n    def go(self): print("C"); super().go()\nclass D(B, C):\n    def go(self): print("D"); super().go()\n\nD().go()\nprint([cls.__name__ for cls in D.__mro__])'),
    DIVIDER,

    section(7, "`@dataclass` — boilerplate-free classes",
        "Auto-generates `__init__`, `__repr__`, `__eq__` (and more) from type-annotated fields."),
    *example('from dataclasses import dataclass, field\n\n@dataclass\nclass Point:\n    x: float\n    y: float\n    tags: list = field(default_factory=list)\n\np = Point(3, 4)\nprint(p)\nprint(p == Point(3, 4))'),
    DIVIDER,

    section(8, "Abstract base classes (`abc`)",
        "Force subclasses to implement specific methods."),
    *example('from abc import ABC, abstractmethod\n\nclass Shape(ABC):\n    @abstractmethod\n    def area(self): ...\n\nclass Square(Shape):\n    def __init__(self, s): self.s = s\n    def area(self): return self.s ** 2\n\nprint(Square(4).area())\ntry: Shape()\nexcept TypeError as e: print("can\'t instantiate:", e)'),

    tricks([
        "Prefer **composition** over deep inheritance trees.",
        "`isinstance(obj, (A, B, C))` checks multiple types in one call.",
        "Use `@dataclass(frozen=True)` to make instances immutable (hashable too).",
        "`hasattr(obj, \"method\")` works for duck-type checks.",
        "`super().__init__()` should be the first line of every subclass `__init__` extending the parent.",
    ]),

    facts([
        "All Python classes ultimately inherit from `object`.",
        "Multiple inheritance was a hot debate in the Java world; Python embraced it via MRO.",
        "`@dataclass` arrived in **Python 3.7** (2018) and is now the standard for value types.",
        "Python's `abc` module models *abstract* methods — closest thing to interfaces.",
    ]),

    pitfalls([
        "Diamond inheritance can be confusing — read `Class.__mro__` to be sure.",
        "Forgetting `super().__init__()` → parent attributes never get set.",
        "Don't override dunders unless you fully understand the protocol (e.g. `__eq__` should also affect `__hash__`).",
    ]),

    *practice(
        warmup=[
            "`Animal` with `speak`; subclass `Cat` and `Dog` overriding `speak`.",
            "Use `super()` inside a subclass `__init__`.",
            "Make a `_protected` attribute and show it's still accessible.",
        ],
        core=[
            "`Shape` base; subclass `Square`, `Triangle`, `Circle` each with `area()`.",
            "`Employee(name, salary)`; subclass `Manager` with `bonus`; override `pay()`.",
            "Add a `@property` so `Person.full_name` returns `f\"{first} {last}\"`.",
            "Use `@dataclass` to make a `Student(name, grade)` class with `__eq__`.",
        ],
        challenge=[
            "Make an ABC `Animal` requiring `speak`; verify a subclass missing it cannot be instantiated.",
            "Create a frozen `@dataclass` and add it to a `set` — confirm it's hashable.",
            "Build a diamond hierarchy `A`, `B(A)`, `C(A)`, `D(B,C)` and print `D.__mro__`.",
            "Implement `Iterable`-style class with `__iter__` to iterate the first `n` Fibonacci numbers.",
        ],
    ),
    solutions("""# Warm-up
class Animal:
    def speak(self): return "..."
class Cat(Animal):
    def speak(self): return "meow"
class Dog(Animal):
    def speak(self): return "woof"

class Vehicle:
    def __init__(self, brand): self.brand = brand
class Car(Vehicle):
    def __init__(self, brand, model):
        super().__init__(brand); self.model = model

class P:
    def __init__(self): self._protected = 42
print(P()._protected)

# Core
import math
class Shape:
    def area(self): raise NotImplementedError
class Square(Shape):
    def __init__(self, s): self.s = s
    def area(self): return self.s ** 2
class Triangle(Shape):
    def __init__(self, b, h): self.b, self.h = b, h
    def area(self): return 0.5 * self.b * self.h
class Circle(Shape):
    def __init__(self, r): self.r = r
    def area(self): return math.pi * self.r ** 2

class Employee:
    def __init__(self, name, salary): self.name, self.salary = name, salary
    def pay(self): return self.salary
class Manager(Employee):
    def __init__(self, name, salary, bonus):
        super().__init__(name, salary); self.bonus = bonus
    def pay(self): return self.salary + self.bonus

class Person:
    def __init__(self, first, last):
        self.first, self.last = first, last
    @property
    def full_name(self): return f"{self.first} {self.last}"

from dataclasses import dataclass
@dataclass
class Student:
    name: str
    grade: int

# Challenge
from abc import ABC, abstractmethod
class Animal2(ABC):
    @abstractmethod
    def speak(self): ...
class Mute(Animal2): pass
try: Mute()
except TypeError as e: print("abstract:", e)

from dataclasses import dataclass
@dataclass(frozen=True)
class P3:
    x: int
    y: int
print({P3(1,2), P3(1,2)})

class A:  pass
class B(A): pass
class C(A): pass
class D(B, C): pass
print([c.__name__ for c in D.__mro__])

class Fib:
    def __init__(self, n): self.n = n
    def __iter__(self):
        a, b = 0, 1
        for _ in range(self.n):
            yield a; a, b = b, a + b
print(list(Fib(8)))
"""),

    quiz([
        ("What does `super()` do?", "Calls the parent class's bound method (next in the MRO)."),
        ("Is there a `private` keyword in Python?", "No — `_name` is convention; `__name` is name-mangled."),
        ("When should you use `@dataclass`?", "For simple value-holding classes — it auto-generates boilerplate."),
        ("What is duck typing?", "If an object has the methods/attributes you need, type doesn't matter."),
    ]),

    recap([
        "Inheritance reuses; `super()` extends; polymorphism swaps behavior.",
        "Encapsulation in Python is by convention — `_protected`, `__mangled`.",
        "`@property` lets you swap attributes for methods without changing the API.",
        "`@dataclass`, `abc.ABC`, and `__mro__` are essential tools for modern OOP.",
    ]),

    next_lesson("19", "Iterators and Generators"),
])


# =============================================================================
# 19 — Iterators & Generators
# =============================================================================
build_notebook("19_Iterators_and_Generators.ipynb", [
    banner("19", "Iterators and Generators",
           "Lazy sequences — compute on demand, save memory, model infinity.",
           learn=[
               "What an iterator IS — `__iter__` + `__next__`",
               "Generator functions with `yield`",
               "Generator expressions and `yield from`",
               "Practical patterns with `itertools`",
           ]),
    DIVIDER,

    section(1, "Iterables vs iterators",
        "**Iterable** — implements `__iter__` (returns a fresh iterator). Lists, dicts, strings…\n"
        "**Iterator** — implements `__next__` (returns next value or raises `StopIteration`)."),
    *example('lst = [1, 2, 3]\nit = iter(lst)\nprint(next(it))   # 1\nprint(next(it))   # 2\nprint(next(it))   # 3\ntry: next(it)\nexcept StopIteration: print("done")'),
    DIVIDER,

    section(2, "Generator functions — `yield`",
        "A function with `yield` becomes a generator.  Calling it returns an iterator; "
        "each `yield` pauses, each `next()` resumes."),
    *example('def squares_up_to(n):\n    for i in range(n):\n        yield i * i\n\nfor s in squares_up_to(5):\n    print(s, end=" ")\nprint()\n\ng = squares_up_to(3)\nprint(next(g), next(g), next(g))'),
    DIVIDER,

    section(3, "Infinite generators",
        "Yield forever; consumer decides when to stop (with `break` or `itertools.islice`)."),
    *example('import itertools\n\ndef naturals():\n    n = 1\n    while True:\n        yield n\n        n += 1\n\nprint(list(itertools.islice(naturals(), 10)))\n\ndef fib():\n    a, b = 0, 1\n    while True:\n        yield a\n        a, b = b, a + b\nprint(list(itertools.islice(fib(), 10)))'),
    DIVIDER,

    section(4, "Generator expressions",
        "Same syntax as list comp but with `()` — lazy."),
    *example('total = sum(x * x for x in range(1_000_000))\nprint(total)\n# No million-element list ever exists in memory!\n\nany_negative = any(x < 0 for x in [3, 7, 2, -1, 5])\nprint(any_negative)'),
    DIVIDER,

    section(5, "`yield from` — delegate to another iterable",
        "Cleanly stream values from a sub-generator."),
    *example('def chain(*iterables):\n    for it in iterables:\n        yield from it\n\nprint(list(chain([1,2], [3,4], (5,))))\n\ndef flatten(nested):\n    for item in nested:\n        if isinstance(item, list):\n            yield from flatten(item)\n        else:\n            yield item\nprint(list(flatten([1, [2, [3, [4, 5]], 6], 7])))'),
    DIVIDER,

    section(6, "Building an iterator class manually",
        "Sometimes you need state more complex than a `yield` expression."),
    *example('class Countdown:\n    def __init__(self, start):\n        self.n = start\n    def __iter__(self):\n        return self\n    def __next__(self):\n        if self.n <= 0:\n            raise StopIteration\n        self.n -= 1\n        return self.n + 1\n\nprint(list(Countdown(5)))'),

    tricks([
        "`itertools.islice(gen, start, stop)` slices a generator without converting to list.",
        "`itertools.chain.from_iterable(matrix)` flattens 1 level.",
        "`itertools.count(start, step)` — like `range` but infinite & supports floats.",
        "`itertools.cycle(seq)` loops forever — perfect for round-robin schedulers.",
        "`itertools.tee(it, n)` clones an iterator into n independent ones.",
        "Generators have a `.send()` method — they can receive values too (coroutines).",
    ]),

    facts([
        "`for x in xs:` is sugar for `it = iter(xs); next(it); ...`.",
        "Generators are **stateful resumable functions** — implemented as continuations.",
        "Reading a file is iteration — `for line in f:` yields each line lazily.",
        "Python's `range` is itself a special iterable, NOT a generator — but it's lazy.",
        "Async generators (`async def` + `yield`) power streaming APIs in modern Python.",
    ]),

    pitfalls([
        "A generator is **single-use** — once exhausted, you must create a new one.",
        "`list(huge_gen)` defeats the purpose of being lazy.",
        "Using a generator twice gives an empty result the second time — you may forget!",
        "Returning from a generator after a `yield` raises `StopIteration` (handled by `for`).",
    ]),

    *practice(
        warmup=[
            "Write a generator `evens(n)` yielding the first n even numbers.",
            "Sum the squares of 1..100 using a generator expression.",
            "Convert `iter(\"abc\")` into a list manually with `next()`.",
        ],
        core=[
            "Write infinite `fib()`; use `itertools.islice` to take the first 20.",
            "Write `take(n, iterable)` returning the first n items as a list.",
            "Write a generator that yields each line of a file without loading it all.",
            "Write `unique(it)` that yields items from `it` skipping duplicates (preserve order).",
        ],
        challenge=[
            "Flatten a deeply nested list using `yield from` recursively.",
            "Implement a `Range`-like class with `__iter__` and `__next__`.",
            "Write a generator that yields prime numbers forever (sieve or trial division).",
            "Use `itertools.tee` to walk the same generator twice independently.",
        ],
    ),
    solutions("""# Warm-up
def evens(n):
    for i in range(n): yield 2*i
print(list(evens(5)))

print(sum(x*x for x in range(1, 101)))

it = iter("abc")
print([next(it) for _ in range(3)])

# Core
import itertools
def fib():
    a, b = 0, 1
    while True:
        yield a; a, b = b, a + b
print(list(itertools.islice(fib(), 20)))

def take(n, it): return list(itertools.islice(it, n))

def lines(path):
    with open(path, encoding="utf-8") as f:
        for line in f: yield line.rstrip()

def unique(it):
    seen = set()
    for x in it:
        if x not in seen:
            seen.add(x); yield x
print(list(unique([1,2,2,3,3,3,4])))

# Challenge
def flatten(xs):
    for x in xs:
        if isinstance(x, list): yield from flatten(x)
        else: yield x
print(list(flatten([1,[2,[3,[4,[5]]]]])))

class MyRange:
    def __init__(self, n): self.n, self.i = n, 0
    def __iter__(self): return self
    def __next__(self):
        if self.i >= self.n: raise StopIteration
        self.i += 1; return self.i - 1
print(list(MyRange(5)))

def primes():
    found = []
    n = 2
    while True:
        if all(n % p for p in found if p*p <= n):
            found.append(n); yield n
        n += 1
print(list(itertools.islice(primes(), 10)))

a, b = itertools.tee(iter([1,2,3,4]))
print(list(a), list(b))
"""),

    quiz([
        ("What does `yield` do?", "Pauses the function and returns a value; resumes on next `next()`."),
        ("Difference: list-comp vs gen-exp?", "List is eager (`[...]`); generator is lazy (`(...)`)."),
        ("Why use generators?", "Memory: process huge or infinite sequences item by item."),
        ("Can a generator be iterated twice?", "No — it's exhausted after one pass."),
    ]),

    recap([
        "Iterators implement `__next__`; iterables implement `__iter__`.",
        "Generators (`yield`) are the easy way to build iterators.",
        "Generator expressions `(...)` give you laziness with comprehension syntax.",
        "`itertools` is a treasure chest: `islice`, `chain`, `count`, `cycle`, `tee`, `combinations`, …",
    ]),

    next_lesson("20", "Decorators"),
])


# =============================================================================
# 20 — Decorators
# =============================================================================
build_notebook("20_Decorators.ipynb", [
    banner("20", "Decorators",
           "Functions that wrap other functions — the Pythonic way to add behavior.",
           learn=[
               "What `@decorator` actually does",
               "Build your own — argument-less, with arguments, and class-based",
               "Preserve metadata with `functools.wraps`",
               "Powerful built-ins: `@lru_cache`, `@property`, `@dataclass`",
           ],
           prereq=["functions"]),
    DIVIDER,

    section(1, "What is a decorator?",
        "A function that takes a function and returns a (usually new) function.\n\n"
        "```python\n@my_decorator\ndef hello(): ...\n```\n\n"
        "is exactly equivalent to:\n\n"
        "```python\nhello = my_decorator(hello)\n```"),
    *example('def shout(func):\n    def wrapper(*args, **kwargs):\n        result = func(*args, **kwargs)\n        return result.upper() + "!"\n    return wrapper\n\n@shout\ndef greet(name):\n    return f"hello, {name}"\n\nprint(greet("alice"))\nprint(greet("bob"))'),
    DIVIDER,

    section(2, "Preserve metadata — `functools.wraps`",
        "Without it, `wrapped.__name__` becomes `\"wrapper\"` and the docstring is lost."),
    *example('import functools, time\n\ndef timer(func):\n    @functools.wraps(func)              # copies name, docstring, etc.\n    def wrapper(*args, **kwargs):\n        start = time.perf_counter()\n        result = func(*args, **kwargs)\n        print(f"{func.__name__} took {time.perf_counter()-start:.4f}s")\n        return result\n    return wrapper\n\n@timer\ndef slow_sum(n):\n    """Return sum of range(n)."""\n    return sum(range(n))\n\nslow_sum(1_000_000)\nprint(slow_sum.__name__, "-", slow_sum.__doc__)'),
    DIVIDER,

    section(3, "Decorators that take arguments",
        "Three levels of nesting — the decorator builds a decorator that builds the wrapper."),
    *example('def repeat(n):\n    def decorator(func):\n        @functools.wraps(func)\n        def wrapper(*args, **kwargs):\n            for _ in range(n):\n                result = func(*args, **kwargs)\n            return result\n        return wrapper\n    return decorator\n\n@repeat(3)\ndef hi(name):\n    print("hi", name)\n\nhi("Sam")'),
    DIVIDER,

    section(4, "Stacking decorators",
        "Applied **bottom-up** — closest to the function runs first."),
    *example('@shout                   # outer\n@repeat(2)               # inner — runs first\ndef bye(name): return f"bye, {name}"\n\nprint(bye("X"))     # repeat 2x, then shout the LAST result'),
    DIVIDER,

    section(5, "Built-in / stdlib decorators",
        "You\'ll use these constantly."),
    *example('from functools import lru_cache\n\n@lru_cache(maxsize=None)\ndef fib(n):\n    return n if n < 2 else fib(n-1) + fib(n-2)\n\nprint(fib(100))    # instant — cache spares us O(2^n) calls\nprint(fib.cache_info())'),
    *example('class Box:\n    def __init__(self, w, h): self.w, self.h = w, h\n\n    @property                    # method → read-only attribute\n    def area(self): return self.w * self.h\n\n    @staticmethod                # no self/cls\n    def description(): return "a 2-D box"\n\nb = Box(3, 4)\nprint(b.area, Box.description())'),

    tricks([
        "Use `@functools.wraps(func)` **always** — debugging is much nicer.",
        "`@functools.cache` (3.9+) is `lru_cache` with no size limit — simpler API.",
        "Class-based decorators: `class Dec: def __call__(self, fn): ...`.",
        "`@dataclass` IS a decorator — it returns the class augmented with methods.",
        "Apply timing / logging to many functions at once with a decorator + module-level loop.",
    ]),

    facts([
        "Decorator syntax `@` was added in Python 2.4 (2004) for functions, 2.6 (2008) for classes.",
        "Decorators are pure syntactic sugar — there's nothing you can't do without them.",
        "`@staticmethod` and `@classmethod` are old-timers, predating the `@` syntax.",
        "Web frameworks like Flask use decorators heavily: `@app.route(\"/\")`.",
    ]),

    pitfalls([
        "Forgetting `functools.wraps` → introspection (and Sphinx docs, IDE help) breaks.",
        "Mutating shared state inside a wrapper can lead to thread-unsafe code.",
        "Order matters when stacking — closest to the function is the *innermost*.",
        "`@lru_cache` on a method including `self` can leak memory (instances never freed).",
    ]),

    *practice(
        warmup=[
            "Write `@log` that prints `\"calling <name>\"` before the call.",
            "Apply your `@log` to a function and confirm it works.",
            "Use `@lru_cache` on a recursive factorial.",
        ],
        core=[
            "Write `@timer` decorator (use `time.perf_counter`).",
            "Write `@retry(n)` that retries on exception up to n times.",
            "Write `@require_int` that raises `TypeError` if any positional arg is not int.",
            "Stack `@timer` and `@retry(3)` on a flaky function and observe.",
        ],
        challenge=[
            "Write a class-based decorator `Counter` that counts calls to the wrapped function.",
            "Write `@memoize` using a `dict` (don't use `lru_cache`).",
            "Write `@deprecated(\"use X instead\")` that prints a warning the first time the function is called.",
            "Write `@cached_property`-equivalent yourself (look up `functools.cached_property` afterward).",
        ],
    ),
    solutions("""# Warm-up
import functools, time, random

def log(func):
    @functools.wraps(func)
    def w(*a, **kw):
        print(f"calling {func.__name__}")
        return func(*a, **kw)
    return w

@log
def hello(): return "hi"
print(hello())

@functools.lru_cache
def fact(n): return 1 if n <= 1 else n * fact(n-1)
print(fact(10))

# Core
def timer(func):
    @functools.wraps(func)
    def w(*a, **kw):
        t = time.perf_counter()
        r = func(*a, **kw)
        print(f"{func.__name__}: {time.perf_counter()-t:.4f}s")
        return r
    return w

def retry(n):
    def deco(func):
        @functools.wraps(func)
        def w(*a, **kw):
            for i in range(n):
                try: return func(*a, **kw)
                except Exception as e:
                    print(f"attempt {i+1}: {e}")
            raise
        return w
    return deco

def require_int(func):
    @functools.wraps(func)
    def w(*a, **kw):
        for x in a:
            if not isinstance(x, int):
                raise TypeError(f"expected int, got {type(x).__name__}")
        return func(*a, **kw)
    return w

@timer
@retry(3)
def flaky():
    if random.random() < 0.7: raise RuntimeError("oops")
    return "ok"

# Challenge
class CallCounter:
    def __init__(self, func):
        self.func = func; self.calls = 0
        functools.update_wrapper(self, func)
    def __call__(self, *a, **kw):
        self.calls += 1
        return self.func(*a, **kw)

@CallCounter
def f(x): return x*x
f(1); f(2); print(f.calls)

def memoize(func):
    cache = {}
    @functools.wraps(func)
    def w(*a):
        if a not in cache: cache[a] = func(*a)
        return cache[a]
    return w

def deprecated(msg):
    def deco(func):
        warned = [False]
        @functools.wraps(func)
        def w(*a, **kw):
            if not warned[0]:
                print(f"DEPRECATED: {func.__name__} — {msg}")
                warned[0] = True
            return func(*a, **kw)
        return w
    return deco

def cached_property(func):
    name = "_cached_" + func.__name__
    @functools.wraps(func)
    def w(self):
        if not hasattr(self, name):
            setattr(self, name, func(self))
        return getattr(self, name)
    return property(w)
"""),

    quiz([
        ("Is `@d` equivalent to `f = d(f)`?", "Yes — exactly."),
        ("Why use `functools.wraps`?", "To preserve the wrapped function's name, doc, and signature."),
        ("How do you write a decorator that takes arguments?", "Three levels: outer takes args, returns decorator, returns wrapper."),
        ("What does `@lru_cache` do?", "Caches function results keyed by arguments — speeds up recursion."),
    ]),

    recap([
        "Decorators wrap a function to add behavior cleanly.",
        "Always use `@functools.wraps(func)` for introspection.",
        "Decorator-with-args = nested function returning a decorator.",
        "Stdlib gems: `lru_cache`, `cache`, `property`, `staticmethod`, `classmethod`, `dataclass`.",
    ]),

    next_lesson("21", "Regular Expressions"),
])


# =============================================================================
# 21 — Regular Expressions
# =============================================================================
build_notebook("21_Regular_Expressions.ipynb", [
    banner("21", "Regular Expressions",
           "A pattern language for matching, extracting, and replacing text.",
           learn=[
               "The most useful regex metacharacters",
               "`re.search / match / findall / sub / split`",
               "Groups, named groups, and back-references",
               "When NOT to use a regex (and what to use instead)",
           ]),
    DIVIDER,

    section(1, "Pattern cheat-sheet",
        "| Pattern | Meaning |\n"
        "|---------|---------|\n"
        "| `.`     | any char (except newline) |\n"
        "| `\\d` `\\D` | digit / non-digit |\n"
        "| `\\w` `\\W` | word char / non-word |\n"
        "| `\\s` `\\S` | whitespace / non-whitespace |\n"
        "| `^` `$`   | start / end of string |\n"
        "| `*` `+` `?` | 0+, 1+, 0 or 1 |\n"
        "| `{n}` `{n,m}` | exact / range repeat |\n"
        "| `[abc]` `[^abc]` | char class / negated |\n"
        "| `(...)`   | capturing group |\n"
        "| `(?P<name>...)` | named group |\n"
        "| `(?:...)` | non-capturing group |\n"
        "| `\\|`      | OR |\n"
        "| `\\b`     | word boundary |\n\n"
        "Always use **raw strings** `r\"...\"` for regex patterns!"),
    DIVIDER,

    section(2, "The key functions",
        "| Function           | Returns |\n"
        "|--------------------|---------|\n"
        "| `re.search(p, s)`  | first match anywhere (or `None`) |\n"
        "| `re.match(p, s)`   | match at start (or `None`) |\n"
        "| `re.fullmatch(p,s)`| match across whole string |\n"
        "| `re.findall(p, s)` | list of all matches |\n"
        "| `re.finditer(p, s)`| iterator of `Match` objects |\n"
        "| `re.sub(p, r, s)`  | replace |\n"
        "| `re.split(p, s)`   | split on pattern |"),
    *example('import re\n\ntext = "Contact: alice@example.com, bob@test.org, call 555-1234."\n\nemails = re.findall(r"[\\w.+-]+@[\\w-]+\\.[\\w.-]+", text)\nprint(emails)\n\nphone = re.search(r"(\\d{3})-(\\d{4})", text)\nif phone:\n    print("area:", phone.group(1), "rest:", phone.group(2))\n    print("full:", phone.group(0))\n\nprint(re.sub(r"\\d", "#", text))           # mask digits\nprint(re.split(r"[,;]\\s*", "a, b;c, d"))'),
    DIVIDER,

    section(3, "Capturing groups",
        "Parentheses capture; access with `.group(n)`.  Name them with `(?P<label>...)`."),
    *example('m = re.search(r"(?P<year>\\d{4})-(?P<month>\\d{2})-(?P<day>\\d{2})", "Date: 2026-06-04")\nprint(m.group("year"), m.group("month"), m.group("day"))\nprint(m.groupdict())'),
    DIVIDER,

    section(4, "Compile once, use often",
        "If you reuse the same pattern, `re.compile` it for speed and clarity."),
    *example('phone_re = re.compile(r"\\b\\d{3}-\\d{4}\\b")\nfor s in ["call 555-1234", "no phone here", "fax 999-8888"]:\n    m = phone_re.search(s)\n    print(s, "->", m.group() if m else None)'),
    DIVIDER,

    section(5, "Useful flags",
        "Combine with `|` — e.g. `re.IGNORECASE | re.MULTILINE`."),
    *example('print(re.findall(r"hello", "Hello, HELLO", re.IGNORECASE))\nprint(re.findall(r"^\\w+", "line1\\nline2\\nline3", re.MULTILINE))'),

    tricks([
        "Use `re.VERBOSE` to write multi-line, commented regex.",
        "Capture groups inside `findall` change its return type — single group returns matches; multi returns tuples.",
        "Replace with a function: `re.sub(r\"\\d+\", lambda m: str(int(m[0])*2), text)`.",
        "`\\b` (word boundary) avoids matching inside words: `\\bcat\\b` won't match \"category\".",
        "Use `re.escape(text)` to safely embed a literal in a pattern.",
    ]),

    facts([
        "Regex was invented by Stephen Kleene in 1956 — predates computers as a math notation.",
        "Python's regex engine is a backtracking NFA; some patterns can blow up exponentially.",
        "A regex CANNOT match nested structures (like balanced parentheses) — use a parser.",
        "VS Code search supports the same regex syntax via Ctrl+Shift+F → `.*` button.",
    ]),

    pitfalls([
        "Forgetting raw strings: `\"\\d\"` is two chars; `r\"\\d\"` is the digit pattern.",
        "Greedy `.*` matches as much as possible — use `.*?` (lazy) when needed.",
        "Don't validate emails with a regex in production — use a library.",
        "Catastrophic backtracking: patterns like `(a+)+b` on long inputs can hang.",
    ]),

    *practice(
        warmup=[
            "Find all digits in `\"abc123def456\"`.",
            "Replace every vowel in `\"programming\"` with `*` using `re.sub`.",
            "Split `\"red, green; blue,  yellow\"` on commas or semicolons (any spacing).",
        ],
        core=[
            "Extract all words of exactly 4 letters from a sentence.",
            "Match dates in `YYYY-MM-DD` format and split into named groups.",
            "Find every hashtag `#word` in a tweet.",
            "Replace double spaces with single ones in any text.",
        ],
        challenge=[
            "Validate a simple US phone number `(123) 456-7890`.",
            "Extract URLs (http/https) from a paragraph.",
            "Find duplicate consecutive words: `\"this is is a test\"` → `[\"is\"]`.",
            "Use `re.VERBOSE` to write a readable email regex with comments.",
        ],
    ),
    solutions("""import re

# Warm-up
print(re.findall(r"\\d+", "abc123def456"))
print(re.sub(r"[aeiou]", "*", "programming"))
print(re.split(r"[,;]\\s*", "red, green; blue,  yellow"))

# Core
print(re.findall(r"\\b\\w{4}\\b", "the quick brown fox jumps over the lazy dog"))

m = re.search(r"(?P<y>\\d{4})-(?P<m>\\d{2})-(?P<d>\\d{2})", "today: 2026-06-04")
print(m.groupdict())

print(re.findall(r"#\\w+", "Loving #Python and #Jupyter today!"))

print(re.sub(r" {2,}", " ", "this  has   too    many spaces"))

# Challenge
print(re.fullmatch(r"\\(\\d{3}\\) \\d{3}-\\d{4}", "(415) 555-1234"))

print(re.findall(r"https?://[\\w./?=&%-]+", "see http://a.com and https://b.org/x?y=1"))

print(re.findall(r"\\b(\\w+) \\1\\b", "this is is a test test of regex"))

EMAIL = re.compile(r'''
    [\\w.+-]+        # local part
    @                # at-sign
    [\\w-]+          # domain name
    (\\.[\\w-]+)+    # one or more dot-suffixes
''', re.VERBOSE)
print(EMAIL.findall("alice@example.com, bob@x.co.uk"))
"""),

    quiz([
        ("Why use raw strings `r\"...\"` for patterns?", "To avoid double-escaping backslashes."),
        ("What does `.*?` mean?", "Lazy match — as few characters as possible."),
        ("Difference: `search` vs `match`?", "`match` anchors at start; `search` looks anywhere."),
        ("What's the symbol for a word boundary?", "`\\b`."),
    ]),

    recap([
        "Use raw strings; learn the metacharacter table.",
        "`search`, `findall`, `sub`, `split` cover 90 % of regex work.",
        "Use groups (`(...)`) and named groups for structured extraction.",
        "Compile reused patterns; beware greedy `.*` and backtracking traps.",
    ]),

    next_lesson("22", "Next Steps"),
])


# =============================================================================
# 22 — Next Steps  (cleaned up; pointers to advanced topics)
# =============================================================================
build_notebook("22_Next_Steps.ipynb", [
    md("""# 22 — Where to Go Next

> You've covered the entire core Python language!
> The next 6 notebooks (`23` → `28`) extend you into **modern, professional Python**.

---

## ✅ You now know

- All built-in types: numbers, strings, lists, tuples, sets, dicts.
- Control flow: conditionals, loops, comprehensions, `match`.
- Functions, lambdas, scope, closures, decorators.
- Object-oriented Python: classes, inheritance, polymorphism, dataclasses, ABCs.
- Iterators, generators, files, exceptions, regex, modules & packages.

---

## 🚀 Coming next in this folder

| Notebook | Topic |
|----------|-------|
| **23** | Type Hints & Modern Python (`typing`, generics, protocols) |
| **24** | Dates, Times & Pathlib in depth |
| **25** | Testing & Debugging (`pytest`, `pdb`, `logging`) |
| **26** | Concurrency & Async (`threading`, `multiprocessing`, `asyncio`) |
| **27** | Best Practices, PEP 8 & Style |
| **28** | Mega Practice Workbook — 60+ problems across all topics |

---

## 🎯 Suggested specialisations

Pick a path that excites you — and stick with one project for ≥ 2 weeks.

### Web & APIs
- **Flask** or **FastAPI** — build REST APIs.
- **Requests** — call other APIs.
- **Jinja2** — HTML templating.

### Data Science & ML
- **NumPy** — array math.
- **pandas** — tabular data.
- **matplotlib / seaborn / plotly** — charts.
- **scikit-learn** — classical ML.
- **PyTorch / TensorFlow** — deep learning.

### Automation
- **Selenium / Playwright** — browser automation.
- **schedule / APScheduler** — cron-like jobs.
- **openpyxl** — Excel manipulation.

### Apps & GUIs
- **Streamlit** — instant data apps.
- **Tkinter / PyQt / Textual** — desktop & TUI.

### DevOps & Scripting
- **Click / Typer** — beautiful CLIs.
- **rich** — gorgeous terminal output.
- **paramiko / fabric** — remote SSH.

---

## 🛠️ Mini-project ideas (small → bigger)

1. **Password generator** — random secure strings with options.
2. **Markdown → HTML converter** — read `.md`, output `.html`.
3. **Expense tracker** — CLI, log expenses, weekly summary, CSV export.
4. **Wikipedia summariser** — fetch a page, print the first paragraph.
5. **Habit tracker** — JSON storage, streak calculation.
6. **Mini quiz game** — load questions from a file, score the user.
7. **Stock price plotter** — fetch with `yfinance`, plot with `matplotlib`.
8. **Text-based RPG** — combat, inventory, save/load.
9. **Pomodoro timer** — `tkinter` + notification.
10. **Personal blog static-site generator** — Markdown + Jinja2.

---

## 📚 Recommended reading

- *Fluent Python* — Luciano Ramalho (the deepest Python book).
- *Effective Python* — Brett Slatkin (90 short rules).
- *Python Tricks* — Dan Bader.
- **Official docs** — `docs.python.org/3` — surprisingly readable.
- **Real Python** — `realpython.com` — high-quality tutorials.

---

## 🏁 Final words

> *"Programs must be written for people to read, and only incidentally for machines to execute."* — Hal Abelson

Keep building. Read other people's code. Break things on purpose. Have fun.
**Happy Pythoning!** 🐍
"""),
    code('# Starter for a mini project — guess the number\nimport random\n\ntarget = random.randint(1, 100)\ntries = 0\nwhile True:\n    guess = int(input("Guess (1-100): "))\n    tries += 1\n    if guess < target: print("higher")\n    elif guess > target: print("lower")\n    else:\n        print(f"🎉 got it in {tries} tries!"); break'),
])


print("\nPart 2c (lessons 18–22) built in", ROOT.resolve())


