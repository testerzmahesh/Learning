"""Build Python learning notebooks — Part 3: lessons 23–28 (modern Python + mega practice)."""
from _nb_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, ROOT,
)


# =============================================================================
# 23 — Type Hints & Modern Python
# =============================================================================
build_notebook("23_Type_Hints.ipynb", [
    banner("23", "Type Hints and Modern Python",
           "Self-documenting code, IDE superpowers, and fewer bugs.",
           learn=[
               "Annotate variables, parameters and return values",
               "Generics with built-in collections (`list[int]`, `dict[str, int]`)",
               "`Optional`, `Union` / `X | Y`, `Any`, `Literal`, `Final`",
               "Static checking with `mypy` and runtime helpers (`typing.get_type_hints`)",
           ],
           prereq=["functions", "OOP basics"]),
    DIVIDER,

    section(1, "Why type hints?",
        "Python is and stays dynamic — annotations are **not enforced** at runtime.  But they:\n\n"
        "- Power IDE autocomplete and inline docs.\n"
        "- Catch bugs early with `mypy` / `pyright`.\n"
        "- Serve as living documentation.\n"
        "- Enable libraries like FastAPI and Pydantic.\n"),
    *example('def greet(name: str, times: int = 1) -> str:\n    return ("Hello " + name + "! ") * times\n\nprint(greet("Sam", 3))\nprint(greet.__annotations__)'),
    DIVIDER,

    section(2, "Built-in generics (Python 3.9+)",
        "Use the built-in types directly — no need to import from `typing` anymore."),
    *example('def total(prices: list[float]) -> float:\n    return sum(prices)\n\ndef name_ages(d: dict[str, int]) -> list[str]:\n    return [f"{n} is {a}" for n, a in d.items()]\n\nprint(total([1.0, 2.5, 3.0]))\nprint(name_ages({"Alice": 30, "Bob": 25}))'),
    DIVIDER,

    section(3, "Optional, Union, and the `|` syntax (3.10+)",
        "`Optional[X]` ≡ `X | None` ≡ `Union[X, None]`."),
    *example('def find_user(uid: int) -> str | None:\n    return "Alice" if uid == 1 else None\n\ndef parse(x: int | str) -> int:\n    return int(x)\n\nprint(find_user(1), find_user(2))\nprint(parse(42), parse("7"))'),
    DIVIDER,

    section(4, "Special hints",
        "| Hint            | Meaning |\n"
        "|-----------------|---------|\n"
        "| `Any`           | escape hatch — accepts anything |\n"
        "| `Literal[\"a\",\"b\"]` | one of a fixed set of values |\n"
        "| `Final`         | promise: never reassigned |\n"
        "| `Callable[[int, int], int]` | function signature |\n"
        "| `TypeAlias`     | name a complex type |"),
    *example('from typing import Any, Literal, Final, Callable, TypeAlias\n\nPI: Final[float] = 3.14159\n\ndef move(direction: Literal["N", "S", "E", "W"]) -> None:\n    print("moving", direction)\nmove("N")\n# move("up")    # mypy flags this; runtime allows it\n\nOp: TypeAlias = Callable[[int, int], int]\n\nadd: Op = lambda a, b: a + b\nprint(add(2, 3))'),
    DIVIDER,

    section(5, "Type-checking your own classes",
        "Annotate attributes — pairs beautifully with `@dataclass`."),
    *example('from dataclasses import dataclass\n\n@dataclass\nclass User:\n    id: int\n    name: str\n    email: str | None = None\n    tags: list[str] = None  # demo only — use field(default_factory=list) in real code\n\nu = User(id=1, name="Ada")\nprint(u)\nprint(User.__annotations__)'),
    DIVIDER,

    section(6, "Static check with `mypy`",
        "Install once with `pip install mypy`, then in a terminal:\n\n"
        "```\nmypy myscript.py\n```\n\n"
        "It reads your annotations and reports type errors **without running** the program."),

    tricks([
        "Type hints are stored in `func.__annotations__` and `cls.__annotations__`.",
        "Use `from __future__ import annotations` at the top of a file to defer evaluation — fixes forward references.",
        "`typing.TYPE_CHECKING` — import only during type checking, never at runtime.",
        "Protocols (`typing.Protocol`) give you structural (duck-typing) interfaces.",
        "FastAPI and Pydantic use type hints **at runtime** for validation & serialisation.",
    ]),

    facts([
        "Type hints were added in **Python 3.5** (2015) via PEP 484.",
        "Python's typing model is *gradual* — annotate as much or as little as you want.",
        "The `|` syntax for unions arrived in **Python 3.10** (2021).",
        "`mypy` is the original type checker; **pyright** (Microsoft, used by Pylance in VS Code) is newer and faster.",
    ]),

    pitfalls([
        "Annotations are **not** enforced at runtime — you must run a type checker.",
        "Mutable defaults still bite even with type hints. Use `field(default_factory=list)` in dataclasses.",
        "Don't annotate every tiny local variable — use hints where they help readers.",
    ]),

    *practice(
        warmup=[
            "Annotate a function `add(a: int, b: int) -> int`.",
            "Annotate a function that returns a `list[str]`.",
            "Annotate a constant `MAX: Final[int] = 100`.",
        ],
        core=[
            "Annotate a function `safe_div(a: float, b: float) -> float | None`.",
            "Build a `@dataclass User` with `id`, `name`, optional `email`.",
            "Write a function `apply(fn: Callable[[int], int], xs: list[int]) -> list[int]`.",
            "Annotate a function accepting `Literal[\"GET\", \"POST\"]` for an HTTP method.",
        ],
        challenge=[
            "Define a `Protocol` `Drawable` with a `draw()` method; show two unrelated classes that satisfy it.",
            "Use `typing.TypedDict` to describe a JSON object `{name: str, age: int}`.",
            "Install `mypy` and run it on a small script with a deliberate type error.",
            "Use `TypeAlias` to name `dict[str, list[int]]` and use it in two functions.",
        ],
    ),
    solutions("""# Warm-up
def add(a: int, b: int) -> int: return a + b
def names() -> list[str]: return ["Alice", "Bob"]
from typing import Final
MAX: Final[int] = 100

# Core
def safe_div(a: float, b: float) -> float | None:
    return None if b == 0 else a / b

from dataclasses import dataclass, field
@dataclass
class User:
    id: int
    name: str
    email: str | None = None

from typing import Callable
def apply(fn: Callable[[int], int], xs: list[int]) -> list[int]:
    return [fn(x) for x in xs]

from typing import Literal
def http(method: Literal["GET", "POST"], url: str) -> None:
    print(method, url)

# Challenge
from typing import Protocol
class Drawable(Protocol):
    def draw(self) -> None: ...

class Circle:
    def draw(self): print("circle")
class Square:
    def draw(self): print("square")
def render(item: Drawable) -> None: item.draw()
render(Circle()); render(Square())

from typing import TypedDict
class Person(TypedDict):
    name: str
    age: int

# In a terminal:  mypy myscript.py

from typing import TypeAlias
Scores: TypeAlias = dict[str, list[int]]
def total(s: Scores) -> dict[str, int]:
    return {k: sum(v) for k, v in s.items()}
"""),

    quiz([
        ("Are type hints enforced at runtime?", "No — they're checked by tools like `mypy`."),
        ("What's the modern way to write a union?", "`X | Y` (Python 3.10+)."),
        ("How do you say \"either a string or None\"?", "`str | None` or `Optional[str]`."),
        ("Which tool ships with VS Code Python extension?", "Pylance (powered by pyright)."),
    ]),

    recap([
        "Annotations document intent and unlock IDE features.",
        "Use built-in generics `list[int]`, `dict[str, int]` in 3.9+.",
        "`X | None` for optionals (3.10+); `Final`, `Literal`, `Callable` for precision.",
        "Run `mypy` / Pylance to catch type errors before runtime.",
    ]),

    next_lesson("24", "Dates Pathlib"),
])


# =============================================================================
# 24 — Dates, Times, and Pathlib
# =============================================================================
build_notebook("24_Dates_and_Pathlib.ipynb", [
    banner("24", "Dates, Times and Pathlib",
           "Two stdlib modules you'll use in every project.",
           learn=[
               "`date`, `time`, `datetime`, `timedelta`",
               "Parse and format with `strptime` / `strftime`",
               "Timezones with `zoneinfo`",
               "Modern paths with `pathlib`",
           ]),
    DIVIDER,

    section(1, "The `datetime` family",
        "| Class      | Holds |\n"
        "|------------|-------|\n"
        "| `date`     | year, month, day |\n"
        "| `time`     | hour, minute, second, microsecond |\n"
        "| `datetime` | both |\n"
        "| `timedelta`| difference / duration |"),
    *example('from datetime import date, datetime, time, timedelta\n\nprint(date.today())\nprint(datetime.now())\nprint(time(14, 30))\n\nbirthday = date(2000, 1, 1)\ntoday = date.today()\nage = today - birthday\nprint("age in days:", age.days)\nprint("age in years:", age.days // 365)'),
    DIVIDER,

    section(2, "Arithmetic with `timedelta`",
        "Add/subtract dates and durations — the natural way."),
    *example('from datetime import date, timedelta\n\ntoday = date.today()\nprint("next week :", today + timedelta(weeks=1))\nprint("yesterday  :", today - timedelta(days=1))\nprint("100 days   :", today + timedelta(days=100))\n\nstart = date(2026, 1, 1)\nend   = date(2026, 12, 31)\nprint("days in 2026:", (end - start).days + 1)'),
    DIVIDER,

    section(3, "Parsing & formatting",
        "`strptime` PARSES a string into a `datetime`; `strftime` FORMATS a `datetime` into a string."),
    *example('from datetime import datetime\n\nraw = "2026-06-04 14:30:00"\ndt = datetime.strptime(raw, "%Y-%m-%d %H:%M:%S")\nprint(dt)\n\n# Format codes:\n#   %Y full year   %m month   %d day\n#   %H hour 0-23   %M minute  %S second\n#   %A weekday     %B month name\nprint(dt.strftime("%A, %B %d, %Y"))\nprint(dt.strftime("%I:%M %p"))'),
    DIVIDER,

    section(4, "ISO 8601 — the universal format",
        "`isoformat()` and `fromisoformat()` are the modern, no-format-string way."),
    *example('from datetime import datetime\n\nnow = datetime.now()\ns = now.isoformat()\nprint(s)\nprint(datetime.fromisoformat(s))'),
    DIVIDER,

    section(5, "Time zones with `zoneinfo` (3.9+)",
        "Use IANA names like `\"America/New_York\"`, `\"Asia/Kolkata\"`."),
    *example('from datetime import datetime\nfrom zoneinfo import ZoneInfo\n\nutc = datetime.now(ZoneInfo("UTC"))\nprint("UTC   :", utc)\nprint("NY    :", utc.astimezone(ZoneInfo("America/New_York")))\nprint("Tokyo :", utc.astimezone(ZoneInfo("Asia/Tokyo")))\nprint("Delhi :", utc.astimezone(ZoneInfo("Asia/Kolkata")))'),
    DIVIDER,

    section(6, "Pathlib — paths as objects",
        "Forget `os.path.join` string-mangling.  `Path` lets you build, inspect, read & write paths."),
    *example('from pathlib import Path\n\np = Path("data") / "users" / "alice.json"     # cross-platform — no \\\\ vs /\nprint(p)\nprint("parent :", p.parent)\nprint("name   :", p.name)\nprint("stem   :", p.stem)\nprint("suffix :", p.suffix)\nprint("parts  :", p.parts)'),
    *example('from pathlib import Path\n\n# Read/write helpers\np = Path("note.txt")\np.write_text("hello pathlib\\n", encoding="utf-8")\nprint(p.read_text(encoding="utf-8"))\n\nprint("exists  :", p.exists())\nprint("absolute:", p.resolve())\nprint("size    :", p.stat().st_size, "bytes")'),
    *example('from pathlib import Path\n\n# Globbing — find files by pattern\nfor py_file in Path.cwd().glob("*.py"):\n    print(py_file.name)\n\nfor nb in Path.cwd().rglob("*.ipynb"):    # rglob = recursive\n    print(nb)'),
    DIVIDER,

    section(7, "Common path operations",
        "All cross-platform — no `os.sep` headaches."),
    *example('from pathlib import Path\n\nd = Path("tmp_demo")\nd.mkdir(exist_ok=True)             # safe — won\'t error if exists\n(d / "a.txt").write_text("A")\n(d / "b.txt").write_text("B")\nfor f in d.iterdir(): print(f)\n\n# Cleanup\nfor f in d.iterdir(): f.unlink()\nd.rmdir()'),

    tricks([
        "`date.today().isoformat()` → `'2026-06-04'` — sortable as a string.",
        "Subtracting two `datetime`s gives a `timedelta`. Get seconds with `.total_seconds()`.",
        "`time.perf_counter()` is the high-resolution timer for benchmarks.",
        "`Path.cwd()` — current dir; `Path.home()` — user home; `Path(__file__)` — current script.",
        "`Path.with_suffix(\".bak\")` swaps the extension cleanly.",
    ]),

    facts([
        "`zoneinfo` (3.9+) replaced the old `pytz` library — uses your OS time zone database.",
        "Unix time epoch is **1970-01-01 00:00:00 UTC**. `time.time()` returns seconds since then.",
        "`pathlib` was added in **Python 3.4** (PEP 428).",
        "Most string operations on paths are cross-platform with `Path` — Windows `\\\\` vs Unix `/`.",
    ]),

    pitfalls([
        "Naive datetimes (no tz) can\'t be safely compared with timezone-aware ones.",
        "Don\'t parse dates with regex — use `strptime` or `fromisoformat`.",
        "`Path / \"sub\"` is concatenation; `Path(\"a\") + \"b\"` raises a `TypeError`.",
        "`shutil.rmtree(path)` for recursive delete — `rmdir` only removes empty dirs.",
    ]),

    *practice(
        warmup=[
            "Print today's date in `YYYY-MM-DD` format.",
            "Print tomorrow's date using `timedelta`.",
            "Print the current weekday name (e.g. \"Friday\").",
        ],
        core=[
            "Compute how many days until New Year 2027.",
            "Parse the string `\"04/06/2026 14:30\"` into a `datetime`.",
            "Format `datetime(2026, 12, 25)` as `\"Christmas falls on a <weekday>\"`.",
            "Print current time in three time zones: UTC, NY, Tokyo.",
        ],
        challenge=[
            "Use `pathlib` to list every `.ipynb` file in the current folder, sorted by size.",
            "Write `make_backup(path)` that copies `note.txt` → `note.txt.bak`.",
            "Count the total size of all `.py` files under the current directory.",
            "Print all weekday names from today through the next 7 days.",
        ],
    ),
    solutions("""from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
from pathlib import Path
import shutil

# Warm-up
print(date.today().isoformat())
print((date.today() + timedelta(days=1)).isoformat())
print(date.today().strftime("%A"))

# Core
print((date(2027, 1, 1) - date.today()).days)

dt = datetime.strptime("04/06/2026 14:30", "%d/%m/%Y %H:%M")
print(dt)

print(f"Christmas falls on a {datetime(2026, 12, 25).strftime('%A')}")

now = datetime.now(ZoneInfo("UTC"))
for zone in ["UTC", "America/New_York", "Asia/Tokyo"]:
    print(f"{zone:20s} {now.astimezone(ZoneInfo(zone))}")

# Challenge
nbs = sorted(Path.cwd().glob("*.ipynb"), key=lambda p: p.stat().st_size)
for p in nbs: print(f"{p.stat().st_size:7d}  {p.name}")

def make_backup(path):
    shutil.copy(path, str(path) + ".bak")

total = sum(p.stat().st_size for p in Path.cwd().rglob("*.py"))
print(f"{total/1024:.1f} KB total")

for i in range(7):
    d = date.today() + timedelta(days=i)
    print(d, d.strftime("%A"))
"""),

    quiz([
        ("Difference between `date` and `datetime`?", "`date` = year/month/day only; `datetime` adds time."),
        ("How do you parse a date string?", "`datetime.strptime(s, format)`."),
        ("Which is preferred today: `os.path` or `pathlib`?", "`pathlib` — object-oriented, cross-platform."),
        ("Which module provides time zones in stdlib?", "`zoneinfo` (Python 3.9+)."),
    ]),

    recap([
        "`datetime` + `timedelta` cover almost all date math.",
        "`strptime` parses, `strftime` formats; ISO 8601 is sortable & universal.",
        "Use `zoneinfo` for time zones — never assume UTC.",
        "`pathlib.Path` replaces string-based path handling — use `/` to join.",
    ]),

    next_lesson("25", "Testing and Debugging"),
])


# =============================================================================
# 25 — Testing & Debugging
# =============================================================================
build_notebook("25_Testing_and_Debugging.ipynb", [
    banner("25", "Testing and Debugging",
           "Find bugs faster — and prove they stay fixed.",
           learn=[
               "Quick checks with `assert`",
               "Real testing with `unittest` and `pytest`",
               "Debugging with `pdb` / `breakpoint()`",
               "Structured logging vs `print`-debugging",
           ]),
    DIVIDER,

    section(1, "`assert` — the simplest check",
        "Use to verify invariants while developing.  Disabled by `python -O`, so **don't** use for "
        "user-input validation."),
    *example('def divide(a, b):\n    assert b != 0, "denominator must be non-zero"\n    return a / b\n\nprint(divide(10, 2))\ntry: divide(1, 0)\nexcept AssertionError as e: print("caught:", e)'),
    DIVIDER,

    section(2, "`unittest` — built into the stdlib",
        "Class-based.  Methods starting with `test_` are auto-discovered."),
    *example('import unittest\n\ndef add(a, b): return a + b\n\nclass TestAdd(unittest.TestCase):\n    def test_positive(self): self.assertEqual(add(2, 3), 5)\n    def test_negative(self): self.assertEqual(add(-1, -2), -3)\n    def test_zero(self):     self.assertEqual(add(0, 0), 0)\n\nunittest.main(argv=[""], exit=False, verbosity=2)'),
    DIVIDER,

    section(3, "`pytest` — the community favorite",
        "Install once: `pip install pytest`.  Then save your tests in `test_*.py` files and run:\n\n"
        "```\npytest -v\n```\n\n"
        "Tests are just functions — no class, no boilerplate.  Use plain `assert`."),
    *example('# Example test file you would save as test_math.py\nCODE = """\ndef add(a, b): return a + b\n\ndef test_add_positive():\n    assert add(2, 3) == 5\n\ndef test_add_negative():\n    assert add(-1, -2) == -3\n\nimport pytest\n@pytest.mark.parametrize("a, b, expected", [\n    (1, 1, 2),\n    (0, 5, 5),\n    (-1, 1, 0),\n])\ndef test_add_param(a, b, expected):\n    assert add(a, b) == expected\n"""\nprint(CODE)'),

    note("**Why pytest?**  Less boilerplate, friendlier failure messages, fixtures, parametrisation, "
         "and a huge plugin ecosystem (`pytest-cov`, `pytest-xdist`, `pytest-mock`)."),
    DIVIDER,

    section(4, "Debugging with `breakpoint()` / `pdb`",
        "Drop `breakpoint()` anywhere in your code → execution pauses → interactive debugger.\n\n"
        "**Commands inside `pdb`:**\n"
        "- `n` next line\n"
        "- `s` step into function\n"
        "- `c` continue\n"
        "- `l` list source\n"
        "- `p var` print value\n"
        "- `q` quit"),
    *example('# Uncomment to try interactively:\n# def buggy(xs):\n#     total = 0\n#     for x in xs:\n#         breakpoint()        # opens pdb here\n#         total += x\n#     return total\n#\n# buggy([1, 2, 3])\nprint("breakpoint() drops into a debugger — try it in a .py file")'),
    DIVIDER,

    section(5, "Logging — better than `print`",
        "Structured, level-based, configurable.  Five levels: `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`."),
    *example('import logging\nlogging.basicConfig(level=logging.INFO,\n                    format="%(asctime)s %(levelname)s %(message)s")\n\nlogger = logging.getLogger("demo")\nlogger.debug("won\'t show — level too low")\nlogger.info("starting up")\nlogger.warning("disk %d%% full", 87)\nlogger.error("connection failed")'),
    DIVIDER,

    section(6, "Coverage & profiling (tools to know)",
        "- `pytest --cov=mypkg` — what fraction of your code is tested.\n"
        "- `python -m cProfile script.py` — find slow functions.\n"
        "- `timeit` — micro-benchmarks for short snippets."),
    *example('import timeit\n\nt_list = timeit.timeit("sum([x*x for x in range(1000)])", number=1000)\nt_gen  = timeit.timeit("sum(x*x for x in range(1000))",  number=1000)\nprint(f"list comp : {t_list:.4f}s")\nprint(f"genexp    : {t_gen:.4f}s")'),

    tricks([
        "`pytest.raises(ValueError)` — assert that a block raises.",
        "Fixtures: `@pytest.fixture` for setup/teardown without `setUp` boilerplate.",
        "`@pytest.mark.parametrize` runs one test against many inputs.",
        "`logging.getLogger(__name__)` per module — best practice.",
        "VS Code: install Python extension → run/debug tests from the gutter.",
    ]),

    facts([
        "Python's `unittest` was modeled after Java's JUnit (the \"xUnit\" family).",
        "`pytest` started as a part of py.test in 2003; it dominates modern Python testing.",
        "Test-driven development (TDD): write the failing test FIRST, then make it pass.",
        "`logging` is thread-safe; `print` is not.",
    ]),

    pitfalls([
        "Don't use `assert` for user-input validation — gets stripped with `python -O`.",
        "Tests that depend on real network or files are *flaky* — mock them.",
        "Don't catch `Exception` in tests — you'd hide real failures.",
        "`print` everywhere → noisy; use `logging` with levels.",
    ]),

    *practice(
        warmup=[
            "Write a function `square(x)` and add 3 `assert` checks.",
            "Convert those asserts into a `unittest.TestCase`.",
            "Replace 3 `print` calls with `logging.info`.",
        ],
        core=[
            "Write `is_palindrome(s)` and create a `pytest`-style file with 4 test cases.",
            "Use `pytest.mark.parametrize` to test `add()` with 5 input pairs.",
            "Use `pytest.raises` to assert that `int(\"x\")` raises `ValueError`.",
            "Use `timeit` to compare a list comp vs a `for+append` loop.",
        ],
        challenge=[
            "Use `pytest` fixtures to share a sample list across multiple tests.",
            "Drop a `breakpoint()` inside a buggy function, find the bug, document the steps.",
            "Use `logging` with a file handler that writes to `app.log`.",
            "Profile a script with `cProfile` and identify the slowest function.",
        ],
    ),
    solutions("""# Warm-up
def square(x): return x * x
assert square(2) == 4
assert square(0) == 0
assert square(-3) == 9

import unittest
class T(unittest.TestCase):
    def test_a(self): self.assertEqual(square(2), 4)
    def test_b(self): self.assertEqual(square(0), 0)
    def test_c(self): self.assertEqual(square(-3), 9)
unittest.main(argv=[""], exit=False, verbosity=0)

import logging
logging.basicConfig(level=logging.INFO)
logging.info("hello"); logging.info("world"); logging.info("done")

# Core — save as test_palindrome.py and run `pytest -v`
PALINDROME = '''
def is_palindrome(s):
    s = s.lower().replace(" ", "")
    return s == s[::-1]

import pytest

def test_simple():        assert is_palindrome("madam")
def test_empty():         assert is_palindrome("")
def test_not():           assert not is_palindrome("hello")
def test_phrase():        assert is_palindrome("A man a plan a canal Panama")

@pytest.mark.parametrize("a, b, exp", [(1,1,2), (0,5,5), (-1,1,0), (10,20,30), (-5,-5,-10)])
def test_add(a, b, exp): assert (a + b) == exp

def test_raises():
    with pytest.raises(ValueError):
        int("x")
'''
print(PALINDROME)

import timeit
t1 = timeit.timeit("[x*x for x in range(1000)]", number=1000)
t2 = timeit.timeit("r=[];\\nfor x in range(1000): r.append(x*x)", number=1000)
print(f"comp: {t1:.4f}  loop: {t2:.4f}")

# Challenge
FIXTURE_DEMO = '''
import pytest

@pytest.fixture
def sample(): return [3, 1, 4, 1, 5, 9, 2, 6]

def test_sum(sample): assert sum(sample) == 31
def test_max(sample): assert max(sample) == 9
def test_len(sample): assert len(sample) == 8
'''
print(FIXTURE_DEMO)

# Logging to a file
import logging
logger = logging.getLogger("app2")
logger.setLevel(logging.INFO)
h = logging.FileHandler("app.log", encoding="utf-8")
h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
logger.addHandler(h)
logger.info("written to app.log")
"""),

    quiz([
        ("Should you use `assert` for user input?", "No — it's stripped with `python -O`."),
        ("Which test runner needs less boilerplate?", "`pytest` — plain functions and `assert`."),
        ("How do you pause for inspection in modern Python?", "Call `breakpoint()`."),
        ("Why prefer `logging` to `print`?", "Levels, formatting, handlers, thread-safety."),
    ]),

    recap([
        "`assert` for invariants; `unittest` / `pytest` for real tests.",
        "Use `pytest.mark.parametrize` and `pytest.raises` to keep tests concise.",
        "`breakpoint()` opens an interactive debugger — `n`, `s`, `c`, `p`, `q`.",
        "Use `logging` (with levels) instead of scattering `print`s.",
    ]),

    next_lesson("26", "Concurrency and Async"),
])


# =============================================================================
# 26 — Concurrency & Async
# =============================================================================
build_notebook("26_Concurrency_and_Async.ipynb", [
    banner("26", "Concurrency and Async",
           "Threading, multiprocessing, and asyncio — pick the right tool.",
           learn=[
               "The GIL — and why it matters",
               "When to use threads vs processes vs async",
               "`concurrent.futures` — the high-level pool API",
               "`asyncio` basics: `async def`, `await`, `asyncio.gather`",
           ]),
    DIVIDER,

    section(1, "The Global Interpreter Lock (GIL)",
        "CPython has a **GIL** — only one thread executes Python bytecode at a time.\n\n"
        "**Consequence:**\n"
        "- Threads help with **I/O-bound** work (waiting on network/disk).\n"
        "- Threads do NOT speed up **CPU-bound** Python code — use processes.\n\n"
        "(Python 3.13 added experimental no-GIL builds; 3.14 will likely make them official.)"),
    DIVIDER,

    section(2, "Threads — for I/O-bound tasks",
        "Cheap to create.  Share memory.  Perfect for many simultaneous downloads."),
    *example('import threading, time, urllib.request\n\nurls = [\n    "https://www.python.org",\n    "https://www.example.com",\n    "https://www.wikipedia.org",\n]\n\ndef fetch(url):\n    t = time.perf_counter()\n    data = urllib.request.urlopen(url, timeout=5).read()\n    print(f"{url:30s} -> {len(data):6d} bytes  ({time.perf_counter()-t:.2f}s)")\n\nstart = time.perf_counter()\nthreads = [threading.Thread(target=fetch, args=(u,)) for u in urls]\nfor t in threads: t.start()\nfor t in threads: t.join()\nprint(f"total: {time.perf_counter()-start:.2f}s")'),
    DIVIDER,

    section(3, "`concurrent.futures` — the easy way",
        "High-level pools for both threads and processes.  Same API, different executor."),
    *example('from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor\nimport math\n\ndef heavy(n): return sum(math.sqrt(i) for i in range(n))\n\n# ThreadPool — good for I/O\nwith ThreadPoolExecutor(max_workers=4) as ex:\n    results = list(ex.map(lambda u: len(u), ["aaaa", "bb", "ccc"]))\nprint("threaded :", results)\n\n# ProcessPool — good for CPU\nif __name__ == "__main__":\n    with ProcessPoolExecutor(max_workers=2) as ex:\n        nums = list(ex.map(heavy, [100_000, 200_000, 300_000]))\n    print("processed:", [round(n, 1) for n in nums])'),
    DIVIDER,

    section(4, "`asyncio` — cooperative concurrency",
        "**One** thread + many awaitable tasks.  Best for thousands of concurrent network calls.\n\n"
        "Keywords:\n"
        "- `async def` — coroutine function.\n"
        "- `await x` — pause, let other tasks run.\n"
        "- `asyncio.gather(...)` — run many tasks concurrently."),
    *example('import asyncio\n\nasync def task(name, secs):\n    print(f"{name} start")\n    await asyncio.sleep(secs)        # NOT time.sleep!\n    print(f"{name} done in {secs}s")\n    return name\n\nasync def main():\n    results = await asyncio.gather(\n        task("A", 1),\n        task("B", 2),\n        task("C", 0.5),\n    )\n    print("all:", results)\n\nawait main()       # in a notebook; use asyncio.run(main()) in a script'),
    DIVIDER,

    section(5, "Choosing the right tool",
        "| Workload | Best tool |\n"
        "|----------|-----------|\n"
        "| Many slow network calls | `asyncio` or threads |\n"
        "| Few I/O calls, simple code | threads |\n"
        "| Heavy CPU math | processes (`ProcessPoolExecutor` / `multiprocessing`) |\n"
        "| Stream processing & web servers | `asyncio` |\n"
        "| Numerical with NumPy | NumPy (releases GIL internally) |"),

    tricks([
        "`time.sleep` in an `async def` BLOCKS the entire loop — use `await asyncio.sleep`.",
        "`asyncio.create_task(coro)` schedules without awaiting immediately.",
        "Use `httpx`/`aiohttp` for true async HTTP — `requests` is sync.",
        "ProcessPool requires the function to be picklable — defined at module top-level.",
        "For CPU work consider NumPy / numba / Cython — often 100× faster than Python loops.",
    ]),

    facts([
        "The GIL has been part of CPython since the beginning — it makes the interpreter simpler.",
        "`asyncio` was added in **Python 3.4** (2014); `async/await` keywords in 3.5.",
        "PyPy and other implementations (Jython, IronPython) don't have a GIL.",
        "`concurrent.futures` (PEP 3148) unified threads & processes behind one API.",
    ]),

    pitfalls([
        "Calling a blocking function (file IO, `time.sleep`, `requests.get`) inside `async def` defeats async.",
        "Shared mutable state across threads needs `Lock` — race conditions otherwise.",
        "Spawning a process is slow — pool them, don't create per task.",
        "On Windows, `ProcessPoolExecutor` requires the `if __name__ == \"__main__\":` guard.",
    ]),

    *practice(
        warmup=[
            "Start two threads that each print numbers 0–4 with a tiny delay.",
            "Use `ThreadPoolExecutor.map` to apply a function to a list.",
            "Define an `async` function that sleeps and prints `\"done\"`.",
        ],
        core=[
            "Fetch 3 URLs sequentially, time it. Then with threads, time it. Compare.",
            "Use `asyncio.gather` to run 5 sleep-1-second tasks; show total time ≈ 1s.",
            "Use a `ProcessPoolExecutor` to compute `factorial(100_000)` for 4 numbers.",
            "Use a `threading.Lock` to safely increment a shared counter from 5 threads.",
        ],
        challenge=[
            "Build an async function that downloads N URLs concurrently using `asyncio.gather`.",
            "Use `concurrent.futures.as_completed` to print results in finish-order.",
            "Wrap a sync function in `asyncio.to_thread` to call it from async code.",
            "Compare wall-clock for a CPU-heavy task across: sequential, threads, processes.",
        ],
    ),
    solutions("""# Warm-up
import threading, time

def go(name):
    for i in range(5):
        print(name, i); time.sleep(0.05)

t1 = threading.Thread(target=go, args=("A",))
t2 = threading.Thread(target=go, args=("B",))
t1.start(); t2.start(); t1.join(); t2.join()

from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor() as ex:
    print(list(ex.map(str.upper, ["hi", "bye"])))

import asyncio
async def demo():
    await asyncio.sleep(0.1); print("done")
await demo()

# Core
import urllib.request, time
urls = ["https://www.python.org", "https://www.example.com", "https://www.wikipedia.org"]
def fetch(u): return len(urllib.request.urlopen(u, timeout=5).read())

t = time.perf_counter()
for u in urls: fetch(u)
print(f"seq: {time.perf_counter()-t:.2f}s")

from concurrent.futures import ThreadPoolExecutor
t = time.perf_counter()
with ThreadPoolExecutor(max_workers=3) as ex:
    list(ex.map(fetch, urls))
print(f"thr: {time.perf_counter()-t:.2f}s")

async def sleeper(i):
    await asyncio.sleep(1); return i
t = time.perf_counter()
print(await asyncio.gather(*[sleeper(i) for i in range(5)]))
print(f"async: {time.perf_counter()-t:.2f}s")

# (ProcessPool — run as a real script; needs __main__ guard)

import threading
counter = 0
lock = threading.Lock()
def inc():
    global counter
    for _ in range(10000):
        with lock: counter += 1
ts = [threading.Thread(target=inc) for _ in range(5)]
for t in ts: t.start()
for t in ts: t.join()
print("counter:", counter)

# Challenge — async downloads (illustrative)
ASYNC_DL = '''
import asyncio, aiohttp
async def get(session, url):
    async with session.get(url) as r:
        return len(await r.text())
async def main(urls):
    async with aiohttp.ClientSession() as s:
        return await asyncio.gather(*[get(s, u) for u in urls])
print(asyncio.run(main(["https://python.org", "https://wikipedia.org"])))
'''
print(ASYNC_DL)

from concurrent.futures import ThreadPoolExecutor, as_completed
def slow(x):
    import time; time.sleep((10 - x) * 0.1); return x
with ThreadPoolExecutor() as ex:
    futs = [ex.submit(slow, i) for i in range(10)]
    for f in as_completed(futs):
        print("done:", f.result())

async def wrap_sync():
    return await asyncio.to_thread(sum, range(1_000_000))
print(await wrap_sync())
"""),

    quiz([
        ("What is the GIL?", "A lock that lets only one thread run Python bytecode at a time."),
        ("Threads help with which kind of workload?", "I/O-bound — they wait, releasing the GIL."),
        ("For CPU-bound parallelism, use…?", "Processes (`ProcessPoolExecutor` / `multiprocessing`) or native libraries."),
        ("What does `await` do?", "Yields control to the event loop until the awaitable is ready."),
    ]),

    recap([
        "I/O bound → threads or asyncio.  CPU bound → processes.",
        "`concurrent.futures` is the easiest threading/processing API.",
        "`asyncio` uses one thread + cooperative tasks — never block it.",
        "Don't share mutable state across threads without a lock.",
    ]),

    next_lesson("27", "Best Practices"),
])


# =============================================================================
# 27 — Best Practices, PEP 8 & Style
# =============================================================================
build_notebook("27_Best_Practices.ipynb", [
    banner("27", "Best Practices, PEP 8 and Style",
           "Code that's a joy for the next human (or future you) to read.",
           learn=[
               "PEP 8 essentials — naming, spacing, line length",
               "The Zen of Python applied to real code",
               "Project structure: virtualenvs, requirements, README, .gitignore",
               "Tooling: `black`, `ruff`, `isort`, `mypy`, pre-commit",
           ]),
    DIVIDER,

    section(1, "PEP 8 — the style guide",
        "**Naming**\n"
        "- `snake_case` for variables, functions, modules.\n"
        "- `PascalCase` for classes.\n"
        "- `UPPER_CASE` for constants.\n"
        "- `_leading_underscore` = internal use.\n\n"
        "**Spacing**\n"
        "- 4 spaces per indent (never tabs).\n"
        "- Two blank lines around top-level functions/classes.\n"
        "- One blank line between methods.\n"
        "- Spaces around operators, after commas: `x = a + b, c`.\n\n"
        "**Lines**\n"
        "- Max 79–100 chars (community often 88, matching Black)."),
    DIVIDER,

    section(2, "The Zen of Python — in practice",
        "Run `import this`.  Then for every chunk of code, ask: does it follow the Zen?"),
    *example('# ❌ clever but unreadable\nresult = [x for x in (lambda f: lambda n: f(f,n))(lambda f,n: [n] + f(f, n-1) if n > 0 else [])(5)]\n\n# ✅ simple — anyone can read\nresult = list(range(5, 0, -1))\nprint(result)'),
    DIVIDER,

    section(3, "Project layout",
        "```\nmyproject/\n├── README.md\n├── pyproject.toml          # modern config\n├── requirements.txt         # pinned deps (alt to pyproject)\n├── .gitignore\n├── .venv/                   # virtualenv (NEVER commit)\n├── src/\n│   └── mypkg/\n│       ├── __init__.py\n│       ├── core.py\n│       └── utils.py\n├── tests/\n│   └── test_core.py\n└── docs/\n```"),
    DIVIDER,

    section(4, "Virtual environments — always",
        "Each project should have its own isolated Python environment.\n\n"
        "```bash\npython -m venv .venv\n# Windows\n.venv\\Scripts\\activate\n# macOS / Linux\nsource .venv/bin/activate\n\npip install -r requirements.txt\n```\n\n"
        "Add `.venv/` to your `.gitignore`."),
    DIVIDER,

    section(5, "Automated formatters & linters",
        "Don't argue about style — let tools fix it.\n\n"
        "| Tool   | Does |\n"
        "|--------|------|\n"
        "| **black** | opinionated formatter — one true style |\n"
        "| **ruff**  | super-fast linter (replaces flake8 + isort + more) |\n"
        "| **isort** | sorts imports (or use ruff/black for it) |\n"
        "| **mypy** / **pyright** | static type checking |\n"
        "| **pre-commit** | runs all of the above before each commit |"),
    DIVIDER,

    section(6, "Good habits checklist",
        "✅ Use `with` for files & locks.\n"
        "✅ Prefer comprehensions over `map`/`filter`.\n"
        "✅ Catch *specific* exceptions, not bare `except:`.\n"
        "✅ Write docstrings for public functions/classes.\n"
        "✅ Functions do **one thing** — if you need 'and' to describe it, split.\n"
        "✅ Constants at the top of the module.\n"
        "✅ Avoid global mutable state.\n"
        "✅ Use `if __name__ == \"__main__\":` for script entry points.\n"
        "✅ Pin dependencies in `requirements.txt` or `pyproject.toml`.\n"
        "✅ Write tests before you fix a bug."),

    tricks([
        "`python -c \"import this\"` — the Zen of Python in your terminal.",
        "`black .` reformats every file in the project in one shot.",
        "`ruff check . --fix` lints and auto-fixes most issues.",
        "`pip freeze > requirements.txt` snapshots your env.",
        "Use `pathlib.Path(__file__).resolve().parent` for script-relative paths.",
        "Name modules with **lowercase** — `my_module.py`, not `MyModule.py`.",
    ]),

    facts([
        "PEP stands for **Python Enhancement Proposal** — the community's design docs.",
        "PEP 8 was written by Guido van Rossum himself (2001).",
        "Black's tagline: \"the uncompromising Python code formatter\".",
        "`pyproject.toml` (PEP 518) is now the modern standard for project config.",
    ]),

    pitfalls([
        "**Premature optimization** — write clear code first, optimize the bottleneck.",
        "**Reinventing the wheel** — check stdlib & PyPI first.",
        "**Mixing tabs and spaces** — Python 3 forbids it; configure your editor.",
        "**Catching everything** — `except Exception:` then `pass` is the worst pattern.",
        "**Magic numbers** — give them named constants.",
        "**No tests** — you don't know if your refactor broke anything.",
    ]),

    *practice(
        warmup=[
            "Rename the variable `x` and the function `doIt` to be PEP 8 compliant.",
            "Add docstrings to a function and a class you've written before.",
            "Add a `.gitignore` line that excludes `.venv/`.",
        ],
        core=[
            "Refactor a 30-line function into 2–3 smaller ones.",
            "Create a virtualenv, install `black` and `ruff`, run both.",
            "Replace 5 magic numbers in some code with named constants.",
            "Add type hints to one of your earlier exercises and run mypy (or Pylance).",
        ],
        challenge=[
            "Lay out a real package: `src/mypkg/`, `tests/`, `pyproject.toml`, `README.md`.",
            "Set up `pre-commit` with `black`, `ruff`, and `mypy` hooks.",
            "Use `dataclass(frozen=True)` to model a value type and write tests.",
            "Rewrite a clumsy notebook script as a clean module with a `main()` and `if __name__ == \"__main__\":`.",
        ],
    ),
    solutions("""# Warm-up — naming
counter = 0                        # was: x
def do_it(): pass                  # was: doIt

def add(a: int, b: int) -> int:
    \"\"\"Return the sum of two integers.\"\"\"
    return a + b

class Wallet:
    \"\"\"Holds a balance and supports deposit / withdraw.\"\"\"

# .gitignore line
GITIGNORE_SAMPLE = '''
.venv/
__pycache__/
*.pyc
.ipynb_checkpoints/
.env
'''

# Core
# Refactor example — long function split:
def process(items):
    cleaned = _clean(items)
    enriched = _enrich(cleaned)
    return _summary(enriched)

def _clean(items):    return [i.strip().lower() for i in items if i.strip()]
def _enrich(items):   return [{"name": n, "length": len(n)} for n in items]
def _summary(items):  return {"count": len(items), "avg_len": sum(i["length"] for i in items) / len(items)}

# pip install black ruff
# black .
# ruff check . --fix

# Named constants instead of magic numbers
MAX_RETRIES = 3
TIMEOUT_SECONDS = 30
DEFAULT_PAGE_SIZE = 50

# Type hints + mypy
def average(xs: list[float]) -> float:
    return sum(xs) / len(xs)
# Run:  mypy myscript.py

# Challenge sketches
PROJECT_LAYOUT = '''
myproject/
├── README.md
├── pyproject.toml
├── .gitignore
├── src/mypkg/__init__.py
├── src/mypkg/core.py
└── tests/test_core.py
'''
print(PROJECT_LAYOUT)

PRECOMMIT = '''
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/psf/black
    rev: 24.4.2
    hooks: [{id: black}]
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.4.0
    hooks: [{id: ruff, args: ["--fix"]}]
  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.10.0
    hooks: [{id: mypy}]
'''
print(PRECOMMIT)
"""),

    quiz([
        ("PEP 8 indentation?", "4 spaces, never tabs."),
        ("Where do constants belong?", "Top of the module, `UPPER_CASE`."),
        ("Why use a virtualenv?", "To isolate dependencies per project."),
        ("What does Black do?", "Reformats your code to a single, opinionated style."),
    ]),

    recap([
        "PEP 8 is your default. Black & Ruff automate it.",
        "Virtualenv + pinned requirements = reproducible projects.",
        "Small functions, named constants, specific exceptions, tests.",
        "Read the Zen of Python. Then write the next function with it in mind.",
    ]),

    next_lesson("28", "Mega Practice"),
])


# =============================================================================
# 28 — Mega Practice Workbook (60+ problems)
# =============================================================================
build_notebook("28_Mega_Practice.ipynb", [
    md("""# 28 — 🏋️ Mega Practice Workbook

> **60+ problems** across every Python topic.
> Each section grows in difficulty: 🟢 warm-up → 🟡 core → 🔴 challenge → 🟣 stretch.
> Solutions are at the bottom of each section (collapsed).
> Type the answers — don't copy-paste.

**How to use this notebook**

1. Pick a section.
2. Read the problem.
3. Write code in the cell below — try 5–10 minutes before peeking.
4. Run, debug, iterate.
5. Open the solution and compare.

---
"""),

    # ----- Section A: Numbers & Strings -----
    md("## 📘 Section A — Numbers & Strings\n"),
    md("""**Problems**

🟢 **A1.** Print all factors of 36.
🟢 **A2.** Sum of digits of `12345`.
🟢 **A3.** Reverse the string `"hello world"`.
🟢 **A4.** Check if `"madam"` is a palindrome.
🟢 **A5.** Count vowels in `"The quick brown fox"`.

🟡 **A6.** Convert `123` to words (`"one hundred twenty three"`) for 1–999.
🟡 **A7.** Generate the first 10 Fibonacci numbers.
🟡 **A8.** Check if a number is prime.
🟡 **A9.** Count uppercase, lowercase and digit characters in any string.
🟡 **A10.** Compress `"aaabbcdddd"` → `"a3b2c1d4"`.

🔴 **A11.** Given a sentence, print the longest word.
🔴 **A12.** Print all primes below 100 using the Sieve of Eratosthenes.
🔴 **A13.** Caesar-cipher a string by N.
🔴 **A14.** Validate a credit card number with the Luhn algorithm.

🟣 **A15.** Convert any integer 1–3999 to a Roman numeral.
"""),
    code("# Your A-section answers here\n"),
    md("""<details><summary>✅ Section A solutions</summary>

```python
# A1
print([i for i in range(1, 37) if 36 % i == 0])

# A2
print(sum(int(d) for d in str(12345)))

# A3
print("hello world"[::-1])

# A4
w = "madam"
print(w == w[::-1])

# A5
print(sum(1 for c in "The quick brown fox".lower() if c in "aeiou"))

# A6  (1-999)
ones = ["", "one","two","three","four","five","six","seven","eight","nine"]
teens = ["ten","eleven","twelve","thirteen","fourteen","fifteen","sixteen","seventeen","eighteen","nineteen"]
tens = ["", "", "twenty","thirty","forty","fifty","sixty","seventy","eighty","ninety"]
def to_words(n):
    parts = []
    if n >= 100:
        parts.append(ones[n//100] + " hundred"); n %= 100
    if 10 <= n < 20: parts.append(teens[n-10])
    else:
        if n >= 20: parts.append(tens[n//10]); n %= 10
        if n > 0:   parts.append(ones[n])
    return " ".join(parts) or "zero"
print(to_words(123))

# A7
a, b = 0, 1
out = []
for _ in range(10):
    out.append(a); a, b = b, a + b
print(out)

# A8
def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True
print([n for n in range(20) if is_prime(n)])

# A9
from collections import Counter
s = "Hello, World 123"
c = Counter(); 
for ch in s:
    if ch.isupper(): c["upper"] += 1
    elif ch.islower(): c["lower"] += 1
    elif ch.isdigit(): c["digit"] += 1
print(dict(c))

# A10
def compress(s):
    out, i = [], 0
    while i < len(s):
        j = i
        while j < len(s) and s[j] == s[i]: j += 1
        out.append(s[i] + str(j-i)); i = j
    return "".join(out)
print(compress("aaabbcdddd"))

# A11
print(max("the quick brown fox jumps over a lazy dog".split(), key=len))

# A12 sieve
def sieve(n):
    sieve = [True]*(n+1); sieve[0] = sieve[1] = False
    for i in range(2, int(n**0.5)+1):
        if sieve[i]:
            for j in range(i*i, n+1, i): sieve[j] = False
    return [i for i, p in enumerate(sieve) if p]
print(sieve(100))

# A13 Caesar
def caesar(s, n):
    out = []
    for ch in s:
        if ch.isalpha():
            base = ord('A') if ch.isupper() else ord('a')
            out.append(chr((ord(ch) - base + n) % 26 + base))
        else: out.append(ch)
    return "".join(out)
print(caesar("Hello, World!", 3))

# A14 Luhn
def luhn(num):
    digits = [int(d) for d in str(num)][::-1]
    total = sum(digits[0::2]) + sum(sum(divmod(2*d, 10)) for d in digits[1::2])
    return total % 10 == 0
print(luhn(4532015112830366))

# A15 Roman
def roman(n):
    vals = [(1000,"M"),(900,"CM"),(500,"D"),(400,"CD"),(100,"C"),(90,"XC"),
            (50,"L"),(40,"XL"),(10,"X"),(9,"IX"),(5,"V"),(4,"IV"),(1,"I")]
    out = []
    for v, sym in vals:
        while n >= v: out.append(sym); n -= v
    return "".join(out)
print(roman(1994))
```
</details>
"""),
    DIVIDER,

    # ----- Section B: Lists, Tuples, Sets, Dicts -----
    md("## 📗 Section B — Lists · Tuples · Sets · Dicts\n"),
    md("""**Problems**

🟢 **B1.** Build a list of squares 1..20.
🟢 **B2.** Find the largest and smallest in `[3, 7, 2, 9, 4]` without `max`/`min`.
🟢 **B3.** Convert `[\"a\",\"b\",\"c\"]` and `[1,2,3]` to `{\"a\":1, \"b\":2, \"c\":3}`.
🟢 **B4.** Dedup `[1,2,2,3,3,3,4]` keeping order.

🟡 **B5.** Rotate a list left by k.
🟡 **B6.** Flatten `[[1,2],[3,[4,5]],[6]]` one level. Then *fully*.
🟡 **B7.** Group words by first letter: `{\"a\": [...], \"b\": [...], ...}`.
🟡 **B8.** Frequency-sort a list: most-common first, ties keep input order.
🟡 **B9.** Find the second largest value in a list (no `sorted`/`max`).
🟡 **B10.** Merge two dicts; on key collision, take the **larger** value.

🔴 **B11.** Implement `chunked(lst, n)` returning a list of n-sized chunks.
🔴 **B12.** Given two lists of ints, return all pairs `(a,b)` with `a+b == target`.
🔴 **B13.** Invert a dict whose values may repeat → key=value, value=list of keys.
🔴 **B14.** Find the running maximum: `[3,1,4,1,5,9,2,6]` → `[3,3,4,4,5,9,9,9]`.

🟣 **B15.** Build a sparse matrix as `{(row, col): value}` and write `add`, `transpose`.
"""),
    code("# Your B-section answers here\n"),
    md("""<details><summary>✅ Section B solutions</summary>

```python
# B1
print([i*i for i in range(1, 21)])

# B2
xs = [3,7,2,9,4]
mn = mx = xs[0]
for x in xs:
    if x < mn: mn = x
    if x > mx: mx = x
print(mn, mx)

# B3
keys, vals = ["a","b","c"], [1,2,3]
print(dict(zip(keys, vals)))

# B4
def dedup(seq):
    seen, out = set(), []
    for x in seq:
        if x not in seen:
            seen.add(x); out.append(x)
    return out
print(dedup([1,2,2,3,3,3,4]))

# B5
def rotate(lst, k):
    k %= len(lst)
    return lst[k:] + lst[:k]
print(rotate([1,2,3,4,5], 2))

# B6  (one level)
nested = [[1,2],[3,[4,5]],[6]]
print([x for sub in nested for x in sub])

# fully
def flatten(xs):
    for x in xs:
        if isinstance(x, list): yield from flatten(x)
        else: yield x
print(list(flatten(nested)))

# B7
from collections import defaultdict
g = defaultdict(list)
for w in ["ant","apple","bat","bear","cat","cow"]:
    g[w[0]].append(w)
print(dict(g))

# B8 frequency-sort, stable on input order
from collections import Counter
def freq_sort(lst):
    c = Counter(lst)
    return sorted(lst, key=lambda x: (-c[x], lst.index(x)))
print(freq_sort([4,5,6,5,4,3,5,6]))

# B9
def second_largest(xs):
    first = second = float('-inf')
    for x in xs:
        if x > first: second, first = first, x
        elif first > x > second: second = x
    return second
print(second_largest([5,2,9,1,7]))

# B10
def merge_max(a, b):
    return {k: max(a.get(k, float('-inf')), b.get(k, float('-inf'))) for k in a.keys() | b.keys()}
print(merge_max({"x":1,"y":5}, {"x":3,"y":2,"z":9}))

# B11
def chunked(lst, n):
    return [lst[i:i+n] for i in range(0, len(lst), n)]
print(chunked(list(range(11)), 3))

# B12
def pair_sum(a, b, t):
    bs = set(b)
    return [(x, t-x) for x in a if (t-x) in bs]
print(pair_sum([1,2,3,4,5], [3,4,5,6,7], 8))

# B13
def invert(d):
    out = {}
    for k, v in d.items(): out.setdefault(v, []).append(k)
    return out
print(invert({"a":1, "b":2, "c":1, "d":2, "e":3}))

# B14
from itertools import accumulate
print(list(accumulate([3,1,4,1,5,9,2,6], max)))

# B15
class Sparse:
    def __init__(self): self.data = {}
    def set(self, r, c, v):
        if v: self.data[(r,c)] = v
        else: self.data.pop((r,c), None)
    def get(self, r, c): return self.data.get((r,c), 0)
    def add(self, other):
        out = Sparse(); out.data = dict(self.data)
        for k, v in other.data.items(): out.set(*k, out.get(*k) + v)
        return out
    def transpose(self):
        out = Sparse(); out.data = {(c,r): v for (r,c), v in self.data.items()}
        return out
```
</details>
"""),
    DIVIDER,

    # ----- Section C: Control Flow & Functions -----
    md("## 📙 Section C — Control Flow & Functions\n"),
    md("""**Problems**

🟢 **C1.** FizzBuzz 1..30.
🟢 **C2.** Print a triangle of `*` from 1 to 5 rows.
🟢 **C3.** Function `is_even(n)`.
🟢 **C4.** Function `mean(*nums)`.

🟡 **C5.** GCD of two numbers (Euclid's algorithm).
🟡 **C6.** Recursive factorial.
🟡 **C7.** Function `power(base, exp)` without using `**`.
🟡 **C8.** Function `flatten` that handles any nesting depth.
🟡 **C9.** Function `make_counter()` returning a closure.

🔴 **C10.** Function `compose(f, g)` returning `lambda x: f(g(x))`.
🔴 **C11.** Function `memoize(fn)` (without `lru_cache`).
🔴 **C12.** Tower of Hanoi — print moves for N disks.
🔴 **C13.** Tail-recursive style sum (you'll hit recursion limit fast).

🟣 **C14.** Decorator `@time_it` that prints elapsed seconds — apply to a sleep function.
"""),
    code("# Your C-section answers here\n"),
    md("""<details><summary>✅ Section C solutions</summary>

```python
# C1
for n in range(1, 31):
    if n % 15 == 0: print("FizzBuzz")
    elif n % 3 == 0: print("Fizz")
    elif n % 5 == 0: print("Buzz")
    else: print(n)

# C2
for r in range(1, 6): print("*" * r)

# C3
def is_even(n): return n % 2 == 0

# C4
def mean(*nums): return sum(nums)/len(nums) if nums else 0

# C5
def gcd(a, b):
    while b: a, b = b, a % b
    return a
print(gcd(48, 18))

# C6
def fact(n): return 1 if n <= 1 else n * fact(n-1)

# C7
def power(b, e):
    if e == 0: return 1
    if e < 0:  return 1 / power(b, -e)
    return b * power(b, e-1)
print(power(2, 10))

# C8
def flatten(xs):
    for x in xs:
        if isinstance(x, (list, tuple)): yield from flatten(x)
        else: yield x
print(list(flatten([1,[2,[3,[4,[5]]]]])))

# C9
def make_counter():
    n = 0
    def step():
        nonlocal n; n += 1; return n
    return step
c = make_counter(); print(c(), c(), c())

# C10
def compose(f, g): return lambda x: f(g(x))
inc, dbl = lambda x: x+1, lambda x: x*2
print(compose(inc, dbl)(5))   # (5*2)+1 = 11

# C11
def memoize(fn):
    cache = {}
    def w(*args):
        if args not in cache: cache[args] = fn(*args)
        return cache[args]
    return w

# C12
def hanoi(n, src, tgt, aux):
    if n == 1: print(f"{src} -> {tgt}"); return
    hanoi(n-1, src, aux, tgt)
    print(f"{src} -> {tgt}")
    hanoi(n-1, aux, tgt, src)
hanoi(3, "A", "C", "B")

# C13 sum via recursion (Python lacks tail-call optimisation!)
import sys; sys.setrecursionlimit(20000)
def rsum(xs, acc=0):
    if not xs: return acc
    return rsum(xs[1:], acc + xs[0])
print(rsum(list(range(100))))

# C14
import time, functools
def time_it(fn):
    @functools.wraps(fn)
    def w(*a, **kw):
        t = time.perf_counter()
        r = fn(*a, **kw)
        print(f"{fn.__name__}: {time.perf_counter()-t:.3f}s")
        return r
    return w

@time_it
def nap(): time.sleep(0.1)
nap()
```
</details>
"""),
    DIVIDER,

    # ----- Section D: OOP & Files -----
    md("## 📕 Section D — OOP, Files & Exceptions\n"),
    md("""**Problems**

🟢 **D1.** Class `Circle` with `area` and `circumference`.
🟢 **D2.** Class `BankAccount` with `deposit`, `withdraw`, `balance`.
🟢 **D3.** Read a file and print line count.
🟢 **D4.** Catch `ZeroDivisionError` with a friendly message.

🟡 **D5.** Class `Stack` with `push`, `pop`, `peek`, `__len__`.
🟡 **D6.** Class `Vector2D` supporting `+`, `-`, `==`, `__repr__`.
🟡 **D7.** Class hierarchy `Shape → Circle, Rectangle, Triangle` each with `area`.
🟡 **D8.** Read `numbers.txt` (one number per line) and print the sum.
🟡 **D9.** Custom exception `InsufficientFunds` raised from `BankAccount.withdraw`.

🔴 **D10.** Class `Matrix(rows, cols)` with `__add__`, `__mul__` (matrix multiply), `__repr__`.
🔴 **D11.** Read a CSV `people.csv` (`name,age`) and group ages by name's first letter.
🔴 **D12.** `with open(...) as src, open(...) as dst:` — copy a file line by line.

🟣 **D13.** Class `LRUCache(capacity)` using `OrderedDict` — supports `get` and `put`.
"""),
    code("# Your D-section answers here\n"),
    md("""<details><summary>✅ Section D solutions</summary>

```python
import math

# D1
class Circle:
    def __init__(self, r): self.r = r
    def area(self): return math.pi * self.r ** 2
    def circumference(self): return 2 * math.pi * self.r

# D2
class BankAccount:
    def __init__(self, bal=0): self._bal = bal
    def deposit(self, x): self._bal += x
    def withdraw(self, x):
        if x > self._bal: raise ValueError("insufficient")
        self._bal -= x
    @property
    def balance(self): return self._bal

# D3
from pathlib import Path
Path("demo.txt").write_text("a\\nb\\nc\\nd\\n")
print(sum(1 for _ in open("demo.txt")))

# D4
try: 1/0
except ZeroDivisionError: print("can't divide by zero")

# D5
class Stack:
    def __init__(self): self._d = []
    def push(self, x): self._d.append(x)
    def pop(self):     return self._d.pop()
    def peek(self):    return self._d[-1]
    def __len__(self): return len(self._d)

# D6
class Vector2D:
    def __init__(self, x, y): self.x, self.y = x, y
    def __add__(self, o): return Vector2D(self.x+o.x, self.y+o.y)
    def __sub__(self, o): return Vector2D(self.x-o.x, self.y-o.y)
    def __eq__(self, o):  return (self.x, self.y) == (o.x, o.y)
    def __repr__(self):   return f"V({self.x},{self.y})"

# D7
from abc import ABC, abstractmethod
class Shape(ABC):
    @abstractmethod
    def area(self): ...
class Circle2(Shape):
    def __init__(self, r): self.r = r
    def area(self): return math.pi * self.r ** 2
class Rectangle(Shape):
    def __init__(self, w, h): self.w, self.h = w, h
    def area(self): return self.w * self.h
class Triangle(Shape):
    def __init__(self, b, h): self.b, self.h = b, h
    def area(self): return 0.5 * self.b * self.h

# D8
Path("numbers.txt").write_text("\\n".join(str(i) for i in range(1, 11)))
print(sum(int(x) for x in open("numbers.txt")))

# D9
class InsufficientFunds(Exception): ...
class Wallet:
    def __init__(self, bal=0): self.bal = bal
    def withdraw(self, x):
        if x > self.bal: raise InsufficientFunds(f"need {x}, have {self.bal}")
        self.bal -= x
try: Wallet(10).withdraw(50)
except InsufficientFunds as e: print("caught:", e)

# D10  (compact Matrix)
class Matrix:
    def __init__(self, rows): self.rows = [list(r) for r in rows]
    @property
    def shape(self): return (len(self.rows), len(self.rows[0]))
    def __add__(self, o):
        return Matrix([[a+b for a,b in zip(r1,r2)] for r1,r2 in zip(self.rows, o.rows)])
    def __mul__(self, o):
        n, m = self.shape; m2, p = o.shape
        assert m == m2
        return Matrix([[sum(self.rows[i][k]*o.rows[k][j] for k in range(m)) for j in range(p)] for i in range(n)])
    def __repr__(self):
        return "Matrix(" + ", ".join(str(r) for r in self.rows) + ")"

# D11 group ages by first letter of name
import csv, io
data = "name,age\\nAlice,30\\nBob,25\\nCara,28\\nDan,40\\nDave,32\\n"
rows = list(csv.DictReader(io.StringIO(data)))
from collections import defaultdict
g = defaultdict(list)
for r in rows: g[r["name"][0]].append(int(r["age"]))
print(dict(g))

# D12
Path("src.txt").write_text("hello\\nworld\\n")
with open("src.txt") as src, open("dst.txt", "w") as dst:
    for line in src: dst.write(line)
print(Path("dst.txt").read_text())

# D13 LRU
from collections import OrderedDict
class LRUCache:
    def __init__(self, capacity): self.cap = capacity; self.d = OrderedDict()
    def get(self, k):
        if k not in self.d: return None
        self.d.move_to_end(k); return self.d[k]
    def put(self, k, v):
        if k in self.d: self.d.move_to_end(k)
        self.d[k] = v
        if len(self.d) > self.cap: self.d.popitem(last=False)
c = LRUCache(2)
c.put(1, "a"); c.put(2, "b"); c.get(1); c.put(3, "c")
print(list(c.d.items()))
```
</details>
"""),
    DIVIDER,

    # ----- Section E: Advanced -----
    md("## 📒 Section E — Advanced: Generators, Decorators, Regex, Modern Python\n"),
    md("""**Problems**

🟡 **E1.** Generator `fib()` — first 20 Fibonacci numbers.
🟡 **E2.** Generator that yields lines from a file lazily.
🟡 **E3.** Decorator `@log` printing function name + args before each call.
🟡 **E4.** Use `Counter` to find the 3 most common words in a paragraph.
🟡 **E5.** Use `re.findall` to extract all email addresses from a string.

🔴 **E6.** Decorator `@retry(n)` retrying on exception.
🔴 **E7.** Generator that yields primes forever; print the first 25.
🔴 **E8.** Use `re.sub` to mask all phone numbers (`XXX-XXXX`) in a string.
🔴 **E9.** Function returning a JSON-serialisable summary of a list of dicts.
🔴 **E10.** Async function downloading 3 URLs using `asyncio.gather` (sketch — needs `aiohttp`).

🟣 **E11.** Build a tiny CLI tool: argparse-driven word-count of a text file.
🟣 **E12.** Implement `chunked` as a generator (not a list).
🟣 **E13.** Use `dataclass(frozen=True)` to build a hashable `Point`; store in a `set`.
🟣 **E14.** Profile two implementations of \"sum of squares\" with `timeit`.
"""),
    code("# Your E-section answers here\n"),
    md("""<details><summary>✅ Section E solutions</summary>

```python
import itertools, functools, re, json, time, timeit

# E1
def fib():
    a, b = 0, 1
    while True:
        yield a; a, b = b, a + b
print(list(itertools.islice(fib(), 20)))

# E2
def lines(path):
    with open(path, encoding="utf-8") as f:
        for line in f: yield line.rstrip()

# E3
def log(fn):
    @functools.wraps(fn)
    def w(*a, **kw):
        print(f"calling {fn.__name__} with {a} {kw}")
        return fn(*a, **kw)
    return w

# E4
from collections import Counter
text = "the quick brown fox jumps over the lazy dog the fox runs fast"
print(Counter(text.split()).most_common(3))

# E5
text2 = "ping alice@example.com or bob@test.org, also carol@x.io"
print(re.findall(r"[\\w.+-]+@[\\w-]+\\.[\\w.-]+", text2))

# E6
def retry(n):
    def deco(fn):
        @functools.wraps(fn)
        def w(*a, **kw):
            for i in range(n):
                try: return fn(*a, **kw)
                except Exception as e:
                    print(f"attempt {i+1} failed: {e}")
            raise
        return w
    return deco

# E7
def primes():
    found = []
    n = 2
    while True:
        if all(n % p for p in found if p*p <= n):
            found.append(n); yield n
        n += 1
print(list(itertools.islice(primes(), 25)))

# E8
print(re.sub(r"\\b\\d{3}-\\d{4}\\b", "XXX-XXXX", "call 555-1234 or 999-8888"))

# E9
def summarise(rows):
    return json.dumps({"count": len(rows), "sample": rows[:3]}, indent=2)
print(summarise([{"a": 1}, {"a": 2}, {"a": 3}, {"a": 4}]))

# E10  (run as script; requires aiohttp)
ASYNC = '''
import asyncio, aiohttp
async def get(s, u):
    async with s.get(u) as r: return len(await r.text())
async def main():
    async with aiohttp.ClientSession() as s:
        return await asyncio.gather(*[get(s, u) for u in [
            "https://python.org", "https://wikipedia.org", "https://example.com"]])
print(asyncio.run(main()))
'''
print(ASYNC)

# E11
CLI = '''
import argparse, pathlib
p = argparse.ArgumentParser()
p.add_argument("file")
args = p.parse_args()
text = pathlib.Path(args.file).read_text(encoding="utf-8")
print("words:", len(text.split()))
'''
print(CLI)

# E12
def chunked(it, n):
    buf = []
    for x in it:
        buf.append(x)
        if len(buf) == n:
            yield buf; buf = []
    if buf: yield buf
print(list(chunked(range(11), 3)))

# E13
from dataclasses import dataclass
@dataclass(frozen=True)
class Point:
    x: int
    y: int
print({Point(1,2), Point(1,2), Point(3,4)})

# E14
t1 = timeit.timeit("sum(x*x for x in range(1000))", number=10000)
t2 = timeit.timeit("sum([x*x for x in range(1000)])", number=10000)
print(f"gen: {t1:.3f}  list: {t2:.3f}")
```
</details>
"""),
    DIVIDER,

    md("""## 🎓 Mini-Projects to Stretch Yourself

Each takes 1–3 hours.  Try one!

1. **Password generator** — random secure strings with options (length, symbols, numbers).
2. **Markdown → HTML** — read `.md`, output `.html` with headings, lists, bold/italic.
3. **Expense Tracker** — CLI to log expenses, weekly summary, CSV export.
4. **Quiz Game** — load questions from JSON, score the user, save high score.
5. **Habit Tracker** — JSON storage, streak calculation, longest streak.
6. **Web Scraper** — fetch a page with `requests`, parse with `bs4`, save to CSV.
7. **Mini Spreadsheet** — store cells in a dict, evaluate simple formulas.
8. **Pomodoro Timer** — `tkinter` GUI + sound notification.
9. **Personal Wiki** — Flask app for Markdown notes.
10. **GitHub stats CLI** — call the GitHub API, print your top repos.

---

## 🏁 You Made It!

> 60+ problems × 5 sections × growing difficulty = serious practice. 🎉

Re-do problems weekly until they feel boring. Then move on to a real project.
"""),
])


print("\nPart 3c (lesson 28) built in", ROOT.resolve())


