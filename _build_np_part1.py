"""NumPy notebooks Part 1 — lessons 00-07 (foundations)."""
from _np_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, ROOT,
)

# =============================================================================
# 00 — Roadmap
# =============================================================================
build_notebook("00_Roadmap.ipynb", [
    md("""# 🔢 NumPy Learning Roadmap

> A 20-lesson structured path from **zero to production-ready** numerical computing.
> Every notebook follows the same layout — concept, examples, tricks, facts,
> pitfalls, three-tier practice, collapsible solutions, and a recap.

---

## 📚 The Curriculum

### Part 1 · Foundations
| # | Topic |
|---|-------|
| 01 | Introduction — what is NumPy? Install & import |
| 02 | Arrays — ndarray creation & attributes |
| 03 | Indexing & Slicing |
| 04 | Data Types (dtype) |
| 05 | Array Operations — arithmetic & comparison |
| 06 | Broadcasting |
| 07 | Array Manipulation — reshape, stack, split |

### Part 2 · Mathematics
| # | Topic |
|---|-------|
| 08 | Universal Functions (ufuncs) |
| 09 | Aggregations & Statistics |
| 10 | Linear Algebra |
| 11 | Random Number Generation |
| 12 | Sorting & Searching |
| 13 | Fancy Indexing & Boolean Masking |

### Part 3 · Advanced & Applied
| # | Topic |
|---|-------|
| 14 | Structured Arrays & Record Arrays |
| 15 | File I/O — save/load arrays |
| 16 | Performance — vectorisation & memory layout |
| 17 | NumPy + pandas integration |
| 18 | Image & Signal processing basics |
| 19 | Best Practices |

### Part 4 · Practice
| # | Topic |
|---|-------|
| 20 | Mega Practice Workbook (50+ problems) |

---

## 🧭 How to use these notebooks
1. **Run every code cell** — then break it on purpose.
2. **Try the practice tiers in order**: 🟢 → 🟡 → 🔴.
3. Never peek at solutions until you've genuinely tried.
4. NumPy rewards experimentation — always `print(arr.shape)` and `print(arr.dtype)`.

## 🗺️ Legend
| Symbol | Meaning |
|--------|---------|
| 🎯 | Learning objectives |
| ⚡ | Trick / shortcut |
| 🧠 | Fun fact |
| 🚧 | Pitfall to avoid |
| 🛠️ | Practice exercise |
| ✅ | Solution |
| 📌 | Recap |

---

## Setup — run once
```bash
pip install numpy matplotlib
```
"""),
])


# =============================================================================
# 01 — Introduction
# =============================================================================
build_notebook("01_Introduction.ipynb", [
    banner("01", "Introduction to NumPy",
           "The foundation of scientific Python — fast N-dimensional arrays.",
           learn=[
               "What NumPy is and why it's 100× faster than pure Python",
               "The `ndarray` — NumPy's core object",
               "Install and import conventions",
               "Your first array — create, inspect, compute",
           ]),
    DIVIDER,

    section(1, "What is NumPy?",
        "**NumPy** (Numerical Python) provides:\n"
        "- A powerful N-dimensional array object (`ndarray`)\n"
        "- Vectorised mathematical operations (no `for` loops)\n"
        "- Foundational C/Fortran routines for linear algebra, FFT, random numbers\n\n"
        "It underpins **pandas, scikit-learn, TensorFlow, PyTorch** — everything numerical in Python."),
    DIVIDER,

    section(2, "Install & import",
        "```bash\npip install numpy matplotlib\n```"),
    *example('import numpy as np\nprint(np.__version__)'),
    DIVIDER,

    section(3, "Why NumPy? Speed comparison",
        "Python lists are **object arrays** — every element is a Python object with overhead.  \n"
        "NumPy arrays are **typed contiguous memory** — operations run in C."),
    *example('import numpy as np\nimport time\n\nn = 1_000_000\n\n# Pure Python list\npython_list = list(range(n))\nt0 = time.perf_counter()\nresult = [x * 2 for x in python_list]\nprint(f"Python list : {time.perf_counter()-t0:.4f}s")\n\n# NumPy array\nnp_array = np.arange(n)\nt0 = time.perf_counter()\nresult = np_array * 2\nprint(f"NumPy array : {time.perf_counter()-t0:.4f}s")'),
    DIVIDER,

    section(4, "Your first ndarray",
        "Create, inspect the key attributes, do some math."),
    *example('import numpy as np\n\narr = np.array([10, 20, 30, 40, 50])\nprint("array   :", arr)\nprint("type    :", type(arr))\nprint("dtype   :", arr.dtype)    # element data type\nprint("shape   :", arr.shape)    # dimensions tuple\nprint("ndim    :", arr.ndim)     # number of dimensions\nprint("size    :", arr.size)     # total elements\nprint("itemsize:", arr.itemsize) # bytes per element\n\n# Arithmetic is element-wise\nprint(arr + 5)\nprint(arr * 2)\nprint(arr ** 2)'),
    DIVIDER,

    section(5, "2-D arrays (matrices)",
        "Pass a list-of-lists to create a 2-D array."),
    *example('matrix = np.array([[1,2,3],[4,5,6],[7,8,9]])\nprint(matrix)\nprint("shape:", matrix.shape)   # (rows, cols)\nprint("ndim :", matrix.ndim)    # 2\n\n# Arithmetic still element-wise\nprint(matrix * 10)\nprint(matrix.T)    # transpose'),

    tricks([
        "Always alias as `np` — universal convention: `import numpy as np`.",
        "`arr.shape` is a tuple — `arr.shape[0]` is rows, `arr.shape[1]` is cols.",
        "`arr.dtype` tells you memory layout — critical for performance and interop.",
        "`np.info(np.sin)` prints full documentation for any NumPy function.",
        "`arr.nbytes` = `arr.itemsize * arr.size` — total bytes used.",
    ]),

    facts([
        "NumPy was created by **Travis Oliphant** in 2005 by merging Numeric and Numarray.",
        "NumPy arrays store data in **contiguous C memory** — no Python object overhead per element.",
        "The `ndarray` name stands for **N-dimensional array** — it works for 1-D, 2-D, 3-D and beyond.",
        "NumPy is the most downloaded Python package on PyPI, with billions of downloads.",
    ]),

    pitfalls([
        "Don't use `np.array([[1,2],[3,4,5]])` — ragged lists create an object array, not a 2-D array.",
        "`type(arr)` is `numpy.ndarray`, not `list` — don't treat them interchangeably.",
        "NumPy arrays are **fixed-size** — you can't append like a list; use `np.concatenate` instead.",
    ]),

    *practice(
        warmup=[
            "Create a 1-D array of integers 1 to 10.",
            "Print its `shape`, `dtype`, `ndim`, and `size`.",
            "Multiply the array by 3 and print the result.",
        ],
        core=[
            "Create a 2-D array (3×4) from a list-of-lists. Print its shape.",
            "Time a Python-list comprehension vs NumPy multiplication on 500 000 elements.",
            "Print the total memory used by a float64 array of 1 million elements.",
            "Create a float32 array and compare its `itemsize` to a float64 array.",
        ],
        challenge=[
            "Create a 3-D array of shape (2, 3, 4). Print shape, ndim, size.",
            "Add a Python list and a NumPy array together — what happens? Why?",
            "Verify that `arr.nbytes == arr.itemsize * arr.size` for any array.",
        ],
    ),
    solutions("""import numpy as np, time

# Warm-up
arr = np.array(range(1, 11))
print(arr.shape, arr.dtype, arr.ndim, arr.size)
print(arr * 3)

# Core
mat = np.array([[1,2,3,4],[5,6,7,8],[9,10,11,12]])
print(mat.shape)

n = 500_000
lst = list(range(n))
t0 = time.perf_counter(); _ = [x*2 for x in lst]; print("list:", time.perf_counter()-t0)
a = np.arange(n)
t0 = time.perf_counter(); _ = a*2; print("numpy:", time.perf_counter()-t0)

big = np.ones(1_000_000)
print(f"{big.nbytes / 1024**2:.1f} MB")

f32 = np.array([1.0], dtype=np.float32); f64 = np.array([1.0], dtype=np.float64)
print(f32.itemsize, f64.itemsize)

# Challenge
arr3 = np.zeros((2,3,4))
print(arr3.shape, arr3.ndim, arr3.size)

lst2 = [1,2,3]
print(np.array([4,5,6]) + lst2)  # NumPy auto-converts the list

a = np.arange(12, dtype=np.float32)
print(a.nbytes == a.itemsize * a.size)
"""),

    quiz([
        ("What is `arr.shape`?", "A tuple of dimension sizes, e.g. `(3, 4)` for a 3×4 matrix."),
        ("Why is NumPy faster than Python lists?", "Contiguous typed memory in C — no per-element Python object overhead."),
        ("What does `arr.dtype` tell you?", "The data type of each element (e.g. `float64`, `int32`)."),
        ("Who created NumPy?", "Travis Oliphant, in 2005."),
    ]),

    recap([
        "NumPy = fast N-dimensional arrays backed by C memory.",
        "Always `import numpy as np`.",
        "Key attributes: `shape`, `dtype`, `ndim`, `size`, `itemsize`, `nbytes`.",
        "Arithmetic is element-wise — no loops needed.",
    ]),

    next_lesson("02", "Array Creation"),
])


# =============================================================================
# 02 — Array Creation
# =============================================================================
build_notebook("02_Array_Creation.ipynb", [
    banner("02", "Array Creation",
           "Every way to make an ndarray — from scratch or from data.",
           learn=[
               "Create arrays from Python sequences",
               "Built-in constructors: `zeros`, `ones`, `arange`, `linspace`, `eye`",
               "Random arrays with `np.random`",
               "Special constructors: `full`, `empty`, `diag`, `meshgrid`",
           ],
           prereq=["NumPy intro"]),
    DIVIDER,

    section(1, "From Python sequences",
        "The most explicit way — wrap any sequence."),
    *example('import numpy as np\n\n# 1-D\na1 = np.array([1, 2, 3, 4])\n\n# 2-D (list of lists)\na2 = np.array([[1,2,3],[4,5,6]])\n\n# Force dtype\na3 = np.array([1, 2, 3], dtype=np.float32)\na4 = np.array([True, False, True], dtype=bool)\n\nfor a in [a1, a2, a3, a4]:\n    print(a, "→ dtype:", a.dtype, "shape:", a.shape)'),
    DIVIDER,

    section(2, "Filled arrays — `zeros`, `ones`, `full`, `empty`",
        "Create arrays of a given shape without specifying every element."),
    *example('print(np.zeros((3, 4)))            # all 0.0\nprint(np.ones((2, 3), dtype=int))   # all 1 (int)\nprint(np.full((3, 3), fill_value=7)) # all 7\nprint(np.empty((2, 2)))              # uninitialized (garbage values — fast)\n\n# Same shape as an existing array\na = np.array([[1,2],[3,4]])\nprint(np.zeros_like(a))\nprint(np.ones_like(a, dtype=float))'),
    DIVIDER,

    section(3, "Range arrays — `arange` and `linspace`",
        "| Function | Like | Use for |\n"
        "|----------|------|---------|\n"
        "| `arange(start, stop, step)` | `range()` | integer or float sequences |\n"
        "| `linspace(start, stop, n)` | evenly spaced | plotting, sampling |"),
    *example('print(np.arange(10))           # 0..9\nprint(np.arange(1, 10, 2))     # 1 3 5 7 9\nprint(np.arange(0, 1, 0.2))    # float steps\n\nprint(np.linspace(0, 1, 5))    # 5 points 0..1 inclusive\nprint(np.linspace(0, 2*np.pi, 7).round(4))  # half circle'),
    DIVIDER,

    section(4, "Identity and diagonal — `eye`, `identity`, `diag`",
        "Useful for linear algebra."),
    *example('print(np.eye(3))               # 3×3 identity\nprint(np.identity(3))          # same\nprint(np.diag([1,2,3]))        # diagonal matrix from vector\nprint(np.diag(np.diag([1,2,3])))  # extract diagonal of a matrix'),
    DIVIDER,

    section(5, "Random arrays",
        "The `np.random` module — essential for simulations and ML."),
    *example('rng = np.random.default_rng(seed=42)  # modern way: reproducible generator\n\nprint(rng.random((2, 3)))              # uniform [0, 1)\nprint(rng.integers(0, 10, size=(3,)))  # random ints\nprint(rng.normal(loc=0, scale=1, size=(4,)))  # standard normal\nprint(rng.choice([10,20,30,40], size=5))       # random choice\nprint(rng.permutation(6))              # shuffle 0..5'),
    DIVIDER,

    section(6, "Meshgrid — 2-D coordinate grids",
        "Generate (x, y) coordinate grids for plotting and vectorised 2-D functions."),
    *example('x = np.linspace(-2, 2, 5)\ny = np.linspace(-2, 2, 5)\nX, Y = np.meshgrid(x, y)\nprint("X shape:", X.shape)\nZ = X**2 + Y**2    # z = x² + y² evaluated at every grid point\nprint(Z.round(1))'),

    tricks([
        "`np.arange` with float steps can have rounding issues — prefer `np.linspace`.",
        "`np.empty` is the fastest constructor — use when you'll fill every element immediately.",
        "`np.random.default_rng(seed)` is the modern API — prefer over legacy `np.random.seed()`.",
        "`np.zeros((n,)) ` vs `np.zeros(n)` — both work; the tuple form generalises to N-D.",
        "`np.logspace(0, 3, 4)` creates `[1, 10, 100, 1000]` — logarithmically spaced.",
    ]),

    facts([
        "`np.linspace` includes both endpoints by default — use `endpoint=False` to exclude.",
        "`np.empty` allocates memory but does NOT zero it — whatever was in RAM is returned.",
        "`np.random.default_rng` uses the **PCG64** algorithm — cryptographically stronger than Mersenne Twister.",
        "NumPy arrays are stored in **row-major (C) order** by default — rows are contiguous in memory.",
    ]),

    pitfalls([
        "`np.arange(0, 1, 0.1)` may produce 10 or 11 elements due to float rounding — use `linspace` for floats.",
        "Never read from `np.empty` before filling it — the values are garbage.",
        "Using the legacy `np.random.seed(42)` is global state — prefer `default_rng(42)` which is instance-based.",
    ]),

    *practice(
        warmup=[
            "Create a 4×4 array of all zeros (float64).",
            "Create a 1-D array from 0 to 20 (inclusive) with step 2.",
            "Create 6 evenly spaced points from 0 to π.",
        ],
        core=[
            "Create a 5×5 identity matrix.",
            "Create a 3×3 diagonal matrix with values [1, 2, 3] on the diagonal.",
            "Generate a 4×4 array of random integers between 1 and 100.",
            "Create a `meshgrid` for x ∈ [-1, 1] and y ∈ [-1, 1] with 5 points each; compute `x² + y²`.",
        ],
        challenge=[
            "Create a 10×10 checkerboard pattern (0s and 1s) without loops.",
            "Generate 1000 samples from N(μ=5, σ=2) and verify mean ≈ 5 and std ≈ 2.",
            "Create a 3-D array of shape (4, 5, 6) filled with the value π, using `full`.",
        ],
    ),
    solutions("""import numpy as np

print(np.zeros((4,4)))
print(np.arange(0, 22, 2))
print(np.linspace(0, np.pi, 6).round(4))

print(np.eye(5))
print(np.diag([1,2,3]))

rng = np.random.default_rng(42)
print(rng.integers(1, 101, size=(4,4)))

x = np.linspace(-1,1,5); y = np.linspace(-1,1,5)
X, Y = np.meshgrid(x, y)
print((X**2 + Y**2).round(2))

# Checkerboard
board = np.zeros((10,10), dtype=int)
board[1::2, ::2] = 1
board[::2, 1::2] = 1
print(board)

# Normal samples
samples = rng.normal(5, 2, 1000)
print(f"mean={samples.mean():.2f}  std={samples.std():.2f}")

# 3-D full
print(np.full((4,5,6), np.pi))
"""),

    quiz([
        ("Difference between `arange` and `linspace`?", "`arange` uses a step size; `linspace` uses a count of points."),
        ("Why use `empty` over `zeros`?", "It's faster — no initialisation. Safe only if you fill every element before reading."),
        ("Modern way to create a reproducible random generator?", "`rng = np.random.default_rng(seed=42)`."),
        ("`zeros_like(a)` does what?", "Creates an array of zeros with the same shape and dtype as `a`."),
    ]),

    recap([
        "`np.array(list)` — from data; `np.zeros/ones/full` — filled; `np.arange/linspace` — sequences.",
        "Use `np.random.default_rng(seed)` for reproducible randomness.",
        "`np.empty` is fastest — but always fill before reading.",
        "`meshgrid` generates coordinate grids for 2-D vectorised functions.",
    ]),

    next_lesson("03", "Indexing and Slicing"),
])


# =============================================================================
# 03 — Indexing & Slicing
# =============================================================================
build_notebook("03_Indexing_and_Slicing.ipynb", [
    banner("03", "Indexing and Slicing",
           "Select any element, row, column, or sub-array — precisely and efficiently.",
           learn=[
               "1-D and N-D integer indexing",
               "Slicing syntax `start:stop:step`",
               "Views vs copies — a critical distinction",
               "Boolean masking",
               "Fancy indexing with integer arrays",
           ],
           prereq=["array creation"]),
    DIVIDER,

    section(1, "Basic indexing — 1-D",
        "Zero-based, negative indices count from the end."),
    *example('import numpy as np\n\narr = np.array([10, 20, 30, 40, 50])\n\nprint(arr[0])    # first\nprint(arr[-1])   # last\nprint(arr[2])    # third element\n\n# Slicing [start:stop:step] — stop is exclusive\nprint(arr[1:4])   # 20, 30, 40\nprint(arr[::2])   # every other: 10, 30, 50\nprint(arr[::-1])  # reversed'),
    DIVIDER,

    section(2, "2-D indexing",
        "Provide a comma-separated index for each dimension: `arr[row, col]`."),
    *example('m = np.array([[1,2,3],[4,5,6],[7,8,9]])\n\nprint(m[0, 0])    # top-left: 1\nprint(m[1, 2])    # row 1, col 2: 6\nprint(m[-1, -1])  # bottom-right: 9\n\n# Slice rows and columns\nprint(m[0, :])    # first row\nprint(m[:, 1])    # second column\nprint(m[0:2, 1:3])  # sub-matrix'),
    DIVIDER,

    section(3, "Views vs copies — the most important NumPy concept",
        "Slicing returns a **view** — modifying it modifies the original.  \n"
        "Use `.copy()` to get an independent copy."),
    *example('arr = np.arange(10)\n\n# Slice = view\nview = arr[2:5]\nview[0] = 99\nprint("original after modifying view:", arr)   # arr is changed!\n\n# Copy = independent\ncopy = arr[2:5].copy()\ncopy[0] = 0\nprint("original after modifying copy:", arr)    # arr is unchanged'),
    DIVIDER,

    section(4, "Boolean masking",
        "Create a True/False array and use it to select elements."),
    *example('arr = np.array([3, -1, 4, -1, 5, 9, -2, 6])\n\nmask = arr > 0\nprint(mask)         # [T F T F T T F T]\nprint(arr[mask])    # [3, 4, 5, 9, 6]\n\n# Inline mask\nprint(arr[arr > 0])\n\n# Modify elements matching mask\narr[arr < 0] = 0\nprint(arr)          # negatives replaced with 0'),
    DIVIDER,

    section(5, "Fancy indexing",
        "Index with an **array of integers** — always returns a copy."),
    *example('arr = np.array([10, 20, 30, 40, 50, 60])\n\n# Select by list of indices\nprint(arr[[0, 2, 4]])    # 10, 30, 50\nprint(arr[[-1, -2]])     # 60, 50\n\n# 2-D fancy indexing\nm = np.arange(12).reshape(3, 4)\nrows = np.array([0, 1, 2])\ncols = np.array([0, 1, 3])\nprint(m[rows, cols])   # m[0,0], m[1,1], m[2,3]'),

    tricks([
        "`arr[::2]` every other; `arr[::-1]` reverse — no copy made (view).",
        "`np.where(condition)` returns the indices of True elements.",
        "`arr[np.newaxis, :]` adds a dimension — same as `arr.reshape(1, -1)`.",
        "Boolean mask on assignment: `arr[arr < 0] = 0` — vectorised clipping.",
        "`arr[..., 0]` selects index 0 along the last axis regardless of ndim.",
    ]),

    facts([
        "NumPy slices return **views** — zero copy; fancy indexing returns **copies** — always new memory.",
        "The `...` (Ellipsis) in indexing means 'all remaining dimensions' — convenient for N-D arrays.",
        "NumPy's boolean masking was directly inspired by MATLAB logical indexing.",
        "Advanced (fancy) indexing triggers a copy because the selected elements may not be contiguous in memory.",
    ]),

    pitfalls([
        "Modifying a slice modifies the original — always `.copy()` if you need independence.",
        "`arr[[0,1,2], [0,1,2]]` selects diagonal elements, NOT a 3×3 sub-array — that's `arr[0:3, 0:3]`.",
        "Boolean mask must have the same length as the axis it indexes — shape mismatch raises.",
        "`arr[1, 2]` vs `arr[1][2]` — both work for 2-D but the first is more efficient (single index op).",
    ]),

    *practice(
        warmup=[
            "From `np.arange(20)`, extract every 3rd element.",
            "From a 3×3 matrix, extract the second row and the third column.",
            "Reverse a 1-D array using slicing.",
        ],
        core=[
            "Create a 5×5 matrix, extract the 3×3 sub-matrix in the top-left corner.",
            "Boolean mask: from `rng.integers(-10, 10, 20)`, keep only positive values.",
            "Fancy index: select rows 0, 2, 4 from a 5×3 matrix.",
            "Set all negative values in an array to 0 using a boolean mask.",
        ],
        challenge=[
            "Create a view, modify it, and prove the original changed. Then do the same with `.copy()`.",
            "Use `np.where(condition, a, b)` to replace negatives with 0 and positives with 1.",
            "From a 4-D array of shape `(2,3,4,5)`, extract all elements along axis 2 index 1.",
        ],
    ),
    solutions("""import numpy as np

arr = np.arange(20)
print(arr[::3])

m = np.arange(1,10).reshape(3,3)
print(m[1, :])   # second row
print(m[:, 2])   # third column

print(np.arange(10)[::-1])

big = np.arange(25).reshape(5,5)
print(big[:3, :3])

rng = np.random.default_rng(42)
a = rng.integers(-10, 10, 20)
print(a[a > 0])

mat = np.arange(15).reshape(5,3)
print(mat[[0,2,4]])

arr2 = rng.integers(-5, 5, 10)
arr2[arr2 < 0] = 0
print(arr2)

# View vs copy
x = np.arange(10)
v = x[2:5]
v[0] = 99
print("view changed original:", x)
c = x[2:5].copy()
c[0] = 0
print("copy left original:", x)

# np.where
a = rng.integers(-5, 5, 10)
print(np.where(a < 0, 0, 1))

# 4-D indexing
arr4 = np.arange(2*3*4*5).reshape(2,3,4,5)
print(arr4[:, :, 1, :].shape)
"""),

    quiz([
        ("Does slicing return a view or a copy?", "A **view** — modifying it modifies the original array."),
        ("Does fancy indexing return a view or a copy?", "A **copy** — always independent."),
        ("How to select all elements > 0 from an array?", "`arr[arr > 0]`."),
        ("What does `arr[::-1]` do?", "Returns the array in reversed order (as a view)."),
    ]),

    recap([
        "Slicing: `arr[start:stop:step]` — returns a view.",
        "Boolean mask: `arr[arr > 0]` — always returns a copy.",
        "Fancy index: `arr[[0,2,4]]` — always returns a copy.",
        "`.copy()` whenever you need an independent array from a slice.",
    ]),

    next_lesson("04", "Data Types (dtype)"),
])


# =============================================================================
# 04 — Data Types
# =============================================================================
build_notebook("04_Data_Types.ipynb", [
    banner("04", "Data Types (dtype)",
           "Choose the right dtype — correctness, memory, and performance all depend on it.",
           learn=[
               "NumPy's dtype system: int, float, complex, bool, string",
               "Specify and cast dtypes",
               "Overflow, precision, and truncation",
               "Structured arrays basics",
           ],
           prereq=["array creation"]),
    DIVIDER,

    section(1, "The dtype zoo",
        "| dtype | Bits | Range / Precision |\n"
        "|-------|------|-------------------|\n"
        "| `int8` | 8 | -128 … 127 |\n"
        "| `int16` | 16 | -32 768 … 32 767 |\n"
        "| `int32` | 32 | -2.1 B … 2.1 B |\n"
        "| `int64` | 64 | -9.2 E … 9.2 E |\n"
        "| `uint8` | 8 | 0 … 255 (images!) |\n"
        "| `float32` | 32 | ~7 significant digits |\n"
        "| `float64` | 64 | ~15 significant digits (default) |\n"
        "| `complex128` | 128 | real + imaginary |\n"
        "| `bool_` | 8 | True / False |\n"
        "| `str_` | varies | fixed-width Unicode |"),
    *example('import numpy as np\n\nfor dt in [np.int8, np.int32, np.int64, np.float32, np.float64, np.complex64, bool]:\n    a = np.array([1], dtype=dt)\n    print(f"{str(dt.__name__):12s}  itemsize={a.itemsize}  dtype={a.dtype}")'),
    DIVIDER,

    section(2, "Specifying dtype at creation",
        "Always specify when you know the type — avoids silent float64 default."),
    *example('a_int  = np.array([1, 2, 3], dtype=np.int32)\na_flt  = np.array([1, 2, 3], dtype=np.float32)\na_bool = np.array([0, 1, 0, 1], dtype=bool)\na_cplx = np.array([1+2j, 3+4j])\n\nfor a in [a_int, a_flt, a_bool, a_cplx]:\n    print(a, "dtype:", a.dtype)'),
    DIVIDER,

    section(3, "Casting with `astype`",
        "`astype` returns a copy with a new dtype."),
    *example('a = np.array([1.7, 2.9, 3.1, -0.8])\n\nprint(a.astype(int))       # truncates (not rounds)\nprint(a.astype(np.int32))  # explicit size\nprint(a.astype(bool))      # 0.0 → False, else True\nprint(a.astype(str))       # string representation\n\n# Rounding before casting\nprint(np.round(a).astype(int))'),
    DIVIDER,

    section(4, "Overflow — a silent killer",
        "Integer overflow wraps silently — no error!"),
    *example('a = np.array([127], dtype=np.int8)\nprint(a + 1)    # wraps to -128 — SILENT overflow!\n\nb = np.array([255], dtype=np.uint8)\nprint(b + 1)    # wraps to 0\n\n# Float precision loss\nprint(np.float32(1.23456789))  # only ~7 sig digits\nprint(np.float64(1.23456789))  # ~15 sig digits'),
    DIVIDER,

    section(5, "Checking and inspecting dtype info",
        "`np.iinfo` / `np.finfo` give limits."),
    *example('print(np.iinfo(np.int8))    # min, max for int8\nprint(np.iinfo(np.int64))   # min, max for int64\nprint(np.finfo(np.float32)) # eps, min, max for float32\nprint(np.finfo(np.float64)) # eps, min, max for float64'),

    tricks([
        "`arr.astype(dtype, copy=False)` avoids a copy if the dtype is already correct.",
        "`np.can_cast(from_dtype, to_dtype, casting='safe')` checks if casting is safe.",
        "`np.result_type(a, b)` returns the dtype that would result from mixing `a` and `b`.",
        "`np.dtype('float32').str` gives the string representation — useful for serialisation.",
        "`arr.view(np.uint8)` reinterprets the raw bytes as uint8 — advanced bit manipulation.",
    ]),

    facts([
        "NumPy's default integer dtype is `int64` on 64-bit systems and `int32` on 32-bit.",
        "The default float dtype is always `float64` — 8 bytes per element.",
        "`uint8` (0–255) is the standard dtype for image pixel data — exactly one byte per channel.",
        "Complex numbers in NumPy are stored as two floats side by side (`float32+float32` for `complex64`).",
    ]),

    pitfalls([
        "Integer overflow is **silent** in NumPy — always use `iinfo` to check ranges.",
        "`astype(int)` **truncates** toward zero, not rounds — `int(1.9) == 1`.",
        "Mixing dtypes in an operation upcasts both to the higher type — `int32 + float32 → float64`.",
        "`np.array([1,2,'3'])` creates a string array — NumPy finds the 'common' dtype.",
    ]),

    *practice(
        warmup=[
            "Create arrays of int8, float32, and bool. Print each `dtype` and `itemsize`.",
            "Cast a float array to int (observe truncation).",
            "Print `np.iinfo(np.int16)` to see min/max.",
        ],
        core=[
            "Demonstrate int8 overflow: start with 120, add 20.",
            "Create a uint8 image-like array (random 0–255), compute mean without overflow.",
            "Cast a float64 array to float32 and measure memory savings.",
            "Use `np.result_type` to predict the dtype of `int32 + float64`.",
        ],
        challenge=[
            "Create a float32 array of a million elements and a float64 array; compare `.nbytes`.",
            "Write a function `safe_add_int8(a, b)` that raises if the result would overflow int8.",
            "Demonstrate that `np.array([1, 2, 'three'])` produces a string array and explain why.",
        ],
    ),
    solutions("""import numpy as np

# Warm-up
for dt in [np.int8, np.float32, bool]:
    a = np.array([1], dtype=dt)
    print(a.dtype, a.itemsize)

a = np.array([1.7, 2.9, -0.8])
print(a.astype(int))   # truncates

print(np.iinfo(np.int16))

# Overflow
a8 = np.array([120], dtype=np.int8)
print(a8 + 20)   # wraps!

# uint8 mean
img = np.random.default_rng(1).integers(0, 256, (100,100), dtype=np.uint8)
print(img.astype(float).mean())   # cast to float before mean to avoid overflow

# float32 vs float64
f32 = np.ones(1_000_000, dtype=np.float32)
f64 = np.ones(1_000_000, dtype=np.float64)
print(f32.nbytes, f64.nbytes)

print(np.result_type(np.int32(0), np.float64(0)))

# Safe add
def safe_add_int8(a, b):
    result = a.astype(np.int16) + b.astype(np.int16)
    info = np.iinfo(np.int8)
    if np.any(result < info.min) or np.any(result > info.max):
        raise OverflowError("int8 overflow")
    return result.astype(np.int8)

print(np.array([1, 2, 'three']))   # dtype = <U21 (unicode string)
"""),

    quiz([
        ("What dtype does NumPy default to for floats?", "`float64` — 8 bytes per element."),
        ("Does `astype(int)` round or truncate?", "Truncates toward zero — `1.9 → 1`, `-1.9 → -1`."),
        ("How to check int8 min/max?", "`np.iinfo(np.int8).min` and `.max`."),
        ("Silent danger with int8?", "Overflow wraps around silently — `127 + 1 = -128`."),
    ]),

    recap([
        "Choose the smallest safe dtype to save memory — but watch overflow.",
        "`astype(dtype)` casts — it truncates floats to int, not rounds.",
        "`iinfo` / `finfo` give exact limits for any numeric dtype.",
        "`uint8` for images, `float32` for GPU/ML models, `float64` for precision.",
    ]),

    next_lesson("05", "Array Operations"),
])


# =============================================================================
# 05 — Array Operations
# =============================================================================
build_notebook("05_Array_Operations.ipynb", [
    banner("05", "Array Operations — Arithmetic & Comparison",
           "Element-wise math, comparison, and logical operations — all without loops.",
           learn=[
               "Element-wise arithmetic: +, -, *, /, //, %, **",
               "Comparison operators producing boolean arrays",
               "Logical operators: `np.logical_and`, `np.logical_or`",
               "Matrix multiplication vs element-wise multiplication",
               "In-place operations",
           ],
           prereq=["array creation", "indexing"]),
    DIVIDER,

    section(1, "Element-wise arithmetic",
        "All standard operators work element-wise on arrays of the same shape."),
    *example('import numpy as np\n\na = np.array([1, 2, 3, 4])\nb = np.array([10, 20, 30, 40])\n\nprint(a + b)      # [11, 22, 33, 44]\nprint(b - a)      # [9, 18, 27, 36]\nprint(a * b)      # [10, 40, 90, 160]\nprint(b / a)      # [10.0, 10.0, 10.0, 10.0]\nprint(b // a)     # integer division\nprint(b % 3)      # modulo\nprint(a ** 2)     # square\nprint(np.sqrt(a)) # square root'),
    DIVIDER,

    section(2, "Scalar operations — broadcasting lite",
        "A scalar is applied to every element — the simplest form of broadcasting."),
    *example('arr = np.arange(1, 6)\nprint(arr + 100)\nprint(arr * 3.14)\nprint(arr ** 2)\nprint(1 / arr)\nprint(np.log(arr.astype(float)))\nprint(np.exp(arr))'),
    DIVIDER,

    section(3, "Comparison operators",
        "Return a boolean array — combine with masks."),
    *example('a = np.array([1, 5, 3, 8, 2, 7])\n\nprint(a > 4)          # [F T F T F T]\nprint(a == 3)         # [F F T F F F]\nprint(a != 3)         # [T T F T T T]\nprint(a >= 5)         # [F T F T F T]\n\n# Combined\nprint((a > 2) & (a < 7))   # use & not "and"\nprint((a < 3) | (a > 6))   # use | not "or"\nprint(~(a > 4))             # NOT'),
    DIVIDER,

    section(4, "Matrix multiplication",
        "`*` is element-wise; `@` or `np.dot` is matrix multiplication."),
    *example('A = np.array([[1,2],[3,4]])\nB = np.array([[5,6],[7,8]])\n\nprint("element-wise * :")\nprint(A * B)\n\nprint("matrix multiply @ :")\nprint(A @ B)\nprint(np.dot(A, B))    # identical to @\n\n# Dot product of two 1-D vectors\nu = np.array([1,2,3])\nv = np.array([4,5,6])\nprint("dot product:", np.dot(u, v))   # 1*4+2*5+3*6 = 32'),
    DIVIDER,

    section(5, "In-place operations",
        "Modify the array without creating a new one — saves memory."),
    *example('arr = np.array([1.0, 2.0, 3.0, 4.0])\nprint("before:", arr)\narr += 10\nprint("after +=:", arr)\narr *= 2\nprint("after *=:", arr)\n\n# np.add(a, b, out=a) — explicit out parameter\na = np.zeros(4)\nnp.add(a, np.ones(4), out=a)\nprint(a)'),

    tricks([
        "`@` (matrix multiply) was introduced in Python 3.5 / NumPy 1.10 — prefer over `np.dot`.",
        "`np.multiply.outer(a, b)` computes the outer product of two 1-D arrays.",
        "`np.clip(arr, lo, hi)` — faster than `arr[arr < lo] = lo; arr[arr > hi] = hi`.",
        "`np.maximum(a, b)` element-wise max of two arrays — not the same as `max(a, b)`.",
        "`arr **= 2` — in-place power; avoids allocating the result array.",
    ]),

    facts([
        "Python's `@` operator for matrix multiplication was proposed by NumPy's community (PEP 465, 2014).",
        "Element-wise operations in NumPy run as tight C loops — no Python overhead per element.",
        "`np.multiply(a, b)` and `a * b` are identical — the operator calls the ufunc.",
        "Integer division `//` and modulo `%` follow C semantics in NumPy for negative numbers.",
    ]),

    pitfalls([
        "`A * B` is element-wise — NOT matrix multiplication. Use `A @ B` for matrix multiply.",
        "Integer arrays: `a / b` always gives float64 — use `a // b` for integer division.",
        "In-place `+=` on a view modifies the original — can be surprising.",
        "Comparing floats: never `arr == 0.1` — use `np.isclose(arr, 0.1)` due to floating-point precision.",
    ]),

    *practice(
        warmup=[
            "Add two arrays element-wise; multiply by a scalar.",
            "Compute element-wise `a**2 + b**2` for two 1-D arrays.",
            "Create a boolean array: elements of `arr` that are divisible by 3.",
        ],
        core=[
            "Compute matrix multiplication of two 3×3 matrices with `@`.",
            "Show that `A * B ≠ A @ B` for 2×2 matrices.",
            "Use `np.clip` to keep all values of a random array in [0, 1].",
            "Compute the dot product of two unit vectors and verify it equals `cos(θ)`.",
        ],
        challenge=[
            "Implement a function `softmax(x)` using only NumPy element-wise ops: `e^x / sum(e^x)`.",
            "Normalise a 3×4 matrix row-wise (subtract row mean, divide by row std).",
            "Use in-place operations to normalise an array to [0, 1] without extra memory.",
        ],
    ),
    solutions("""import numpy as np

a = np.array([1,2,3,4]); b = np.array([4,3,2,1])
print(a + b)
print(a**2 + b**2)
print(a % 3 == 0)

A = np.arange(1,10).reshape(3,3); B = A.T
print(A @ B)
print(A * B)

rng = np.random.default_rng(42)
x = rng.normal(0, 1, 10)
print(np.clip(x, 0, 1))

# dot product angle
u = np.array([1,0]); v = np.array([0,1])
print(np.dot(u, v))   # cos(90°) = 0

# Softmax
def softmax(x):
    e = np.exp(x - x.max())   # stability trick
    return e / e.sum()
print(softmax(np.array([1.0, 2.0, 3.0])))

# Row-wise normalise
M = rng.normal(0, 1, (3,4))
M_norm = (M - M.mean(axis=1, keepdims=True)) / M.std(axis=1, keepdims=True)
print(M_norm.round(3))
"""),

    quiz([
        ("`A * B` vs `A @ B`?", "`*` is element-wise; `@` is matrix multiplication."),
        ("How to compare floats safely?", "`np.isclose(a, b)` — never `==` for floats."),
        ("What does `np.clip(arr, 0, 1)` do?", "Clips all values to the range [0, 1]."),
        ("What is the `@` operator in Python?", "Matrix multiplication — defined in PEP 465."),
    ]),

    recap([
        "All arithmetic operators work element-wise — no loops.",
        "`@` for matrix multiply; `*` for element-wise.",
        "Comparison operators return boolean arrays — combine with `&`, `|`, `~`.",
        "In-place operators (`+=`, `*=`) save memory — modify the array in place.",
    ]),

    next_lesson("06", "Broadcasting"),
])


# =============================================================================
# 06 — Broadcasting
# =============================================================================
build_notebook("06_Broadcasting.ipynb", [
    banner("06", "Broadcasting",
           "Operate on arrays of different shapes — NumPy stretches them to match.",
           learn=[
               "The broadcasting rules (3 rules, always applied in order)",
               "Scalar × array, vector × matrix, column vector × row vector",
               "When broadcasting fails and why",
               "Practical patterns: normalisation, outer products, distance matrices",
           ],
           prereq=["array operations"]),
    DIVIDER,

    section(1, "What is broadcasting?",
        "When two arrays have different shapes, NumPy tries to make them compatible by  \n"
        "**virtually** expanding the smaller one — without copying data."),
    *example('import numpy as np\n\n# Scalar broadcasts over array\na = np.array([1, 2, 3, 4])\nprint(a + 10)       # [11, 12, 13, 14]\nprint(a * 2.5)      # [2.5, 5.0, 7.5, 10.0]\n\n# 1-D array broadcasts over 2-D\nmat = np.ones((3, 4))\nvec = np.array([1, 2, 3, 4])   # shape (4,)\nprint(mat + vec)    # each row gets [1,2,3,4] added'),
    DIVIDER,

    section(2, "The 3 broadcasting rules",
        "1. If arrays have different numbers of dimensions, **prepend 1s** to the smaller shape.  \n"
        "2. Arrays with size 1 along a dimension are **stretched** to match the other.  \n"
        "3. If shapes still don't match and neither is 1, **raise an error**."),
    *example('# Rule 1 & 2 in action\na = np.array([[1],[2],[3]])     # shape (3,1)\nb = np.array([10, 20, 30, 40]) # shape (4,)\n# a becomes (3,1), b becomes (1,4) → broadcast to (3,4)\nprint(a + b)\nprint((a + b).shape)\n\n# What fails:\ntry:\n    np.array([1,2,3]) + np.array([1,2,3,4])\nexcept ValueError as e:\n    print("Error:", e)'),
    DIVIDER,

    section(3, "Row vs column vectors",
        "Shape `(n,)` is 1-D; `(n,1)` is column vector; `(1,n)` is row vector."),
    *example('row = np.array([[1, 2, 3, 4]])   # shape (1,4)\ncol = np.array([[10],[20],[30]]) # shape (3,1)\nprint(row + col)                 # broadcasts to (3,4)\n# This is an outer sum!'),
    DIVIDER,

    section(4, "Practical broadcasting patterns",
        "Common real-world uses."),
    *example('# 1. Centre each column of a matrix (subtract column mean)\ndata = np.array([[1,2,3],[4,5,6],[7,8,9]], dtype=float)\ncol_mean = data.mean(axis=0)        # shape (3,)\ncentered = data - col_mean           # broadcasts: (3,3) - (3,)\nprint(centered)\n\n# 2. Normalise each row to [0, 1]\nrow_min  = data.min(axis=1, keepdims=True)   # (3,1)\nrow_max  = data.max(axis=1, keepdims=True)   # (3,1)\nnorm = (data - row_min) / (row_max - row_min)\nprint(norm)\n\n# 3. Pairwise squared distances\nx = np.array([1, 2, 3])         # 3 points\ndiffs = x[:, np.newaxis] - x[np.newaxis, :]  # (3,1)-(1,3) → (3,3)\nprint(diffs**2)'),

    tricks([
        "`arr[:, np.newaxis]` converts 1-D `(n,)` to column vector `(n,1)` — broadcasting trick.",
        "`arr[np.newaxis, :]` converts 1-D `(n,)` to row vector `(1,n)`.",
        "`keepdims=True` in aggregations like `mean(axis=0, keepdims=True)` preserves shape for broadcasting.",
        "`np.broadcast_shapes(s1, s2)` predicts the output shape without computing.",
        "Broadcasting is **zero-copy** — arrays are not physically repeated in memory.",
    ]),

    facts([
        "Broadcasting was invented for NumPy but is now in PyTorch, TensorFlow, and JAX — the concept is universal.",
        "The term 'broadcasting' was coined by APL (1960s) — one of NumPy's inspirations.",
        "`np.broadcast_to(arr, shape)` creates a broadcasted view — useful for reading, not writing.",
        "NumPy's broadcasting is O(1) memory — virtual expansion, no data duplication.",
    ]),

    pitfalls([
        "Shape `(n,)` and shape `(n,1)` behave differently in broadcasting — always check with `arr.shape`.",
        "Writing to a broadcasted view (`np.broadcast_to`) raises `ValueError` — it's read-only.",
        "Forgetting `keepdims=True` makes subtraction fail: `(3,4) - (3,)` broadcasts differently than `(3,4) - (3,1)`.",
        "Don't rely on broadcasting for very large arrays if you run out of RAM — the result materialises.",
    ]),

    *practice(
        warmup=[
            "Add a 1-D array `[1,2,3]` to each row of a 3×3 matrix.",
            "Subtract the column mean from each column of a 4×4 matrix.",
            "Create an outer sum: column `[1,2,3]` + row `[10,20,30]`.",
        ],
        core=[
            "Normalise a 5×4 data matrix row-wise to [0, 1] using broadcasting.",
            "Compute a 4×4 pairwise Euclidean distance matrix for 4 1-D points.",
            "Broadcast a scalar to subtract the global mean from a 3×3 matrix.",
            "Use `keepdims=True` to normalise each column to zero mean.",
        ],
        challenge=[
            "Compute an outer product `u ⊗ v` using broadcasting (no `np.outer`).",
            "Compute pairwise dot products between all rows of a (5,3) matrix using broadcasting.",
            "Predict `np.broadcast_shapes((3,1,4), (1,5,4))` and verify.",
        ],
    ),
    solutions("""import numpy as np

a = np.array([1,2,3])
m = np.arange(9).reshape(3,3)
print(m + a)

data = np.arange(16, dtype=float).reshape(4,4)
print(data - data.mean(axis=0))

col = np.array([[1],[2],[3]]); row = np.array([10,20,30])
print(col + row)

# Row normalise
r_min = data.min(axis=1, keepdims=True); r_max = data.max(axis=1, keepdims=True)
print(((data - r_min) / (r_max - r_min)).round(3))

# Pairwise distance
pts = np.array([1.0, 3.0, 7.0, 10.0])
print((pts[:, np.newaxis] - pts[np.newaxis, :])**2)

# Outer product
u = np.array([1,2,3]); v = np.array([4,5,6])
print(u[:, np.newaxis] * v[np.newaxis, :])

# Broadcast shapes
print(np.broadcast_shapes((3,1,4), (1,5,4)))
"""),

    quiz([
        ("3 broadcasting rules in brief?", "1. Pad smaller shape with 1s. 2. Stretch size-1 dims. 3. Error if neither is 1."),
        ("How to turn shape `(n,)` into a column vector?", "`arr[:, np.newaxis]` → shape `(n,1)`."),
        ("Why use `keepdims=True`?", "Preserves the reduced dimension as size-1 so broadcasting with the original array works."),
        ("Is broadcasting zero-copy?", "Yes — arrays are virtually extended, no data duplication."),
    ]),

    recap([
        "Broadcasting virtually extends arrays to compatible shapes — zero memory cost.",
        "Three rules — prepend 1s, stretch size-1 dims, error if incompatible.",
        "Use `[:, np.newaxis]` and `[np.newaxis, :]` to control shape.",
        "`keepdims=True` preserves dimensions after aggregation.",
    ]),

    next_lesson("07", "Array Manipulation"),
])


# =============================================================================
# 07 — Array Manipulation
# =============================================================================
build_notebook("07_Array_Manipulation.ipynb", [
    banner("07", "Array Manipulation",
           "Reshape, stack, split, flatten, and transpose your arrays.",
           learn=[
               "`reshape`, `flatten`, `ravel` — change shape",
               "`transpose` / `.T` — swap axes",
               "`concatenate`, `stack`, `vstack`, `hstack` — combine arrays",
               "`split`, `hsplit`, `vsplit` — divide arrays",
               "`squeeze` / `expand_dims` — add or remove size-1 axes",
           ],
           prereq=["broadcasting"]),
    DIVIDER,

    section(1, "Reshaping",
        "`reshape` returns a view when possible — use `-1` to let NumPy compute one dimension."),
    *example('import numpy as np\n\narr = np.arange(12)\nprint(arr.reshape(3, 4))\nprint(arr.reshape(2, 6))\nprint(arr.reshape(-1, 3))   # auto-compute rows: 4 rows\nprint(arr.reshape(3, -1))   # auto-compute cols\n\n# reshape returns a view when possible\nview = arr.reshape(3, 4)\nview[0, 0] = 99\nprint("original arr[0]:", arr[0])   # changed!'),
    DIVIDER,

    section(2, "Flatten and ravel",
        "`flatten()` always returns a copy; `ravel()` returns a view when possible."),
    *example('m = np.array([[1,2,3],[4,5,6]])\nprint(m.flatten())     # copy — always 1-D\nprint(m.ravel())       # view if possible\n\n# Flatten modifies copy, ravel modifies original\nf = m.flatten(); f[0] = 99; print("m unchanged:", m[0,0])\nr = m.ravel();   r[0] = 99; print("m changed  :", m[0,0])'),
    DIVIDER,

    section(3, "Transpose",
        "Swaps axes — `arr.T` is the most common shorthand."),
    *example('m = np.array([[1,2,3],[4,5,6]])  # shape (2,3)\nprint(m.T)               # shape (3,2)\nprint(m.T.shape)\n\n# Explicit axis swap for N-D\narr3 = np.arange(24).reshape(2,3,4)\nprint(arr3.transpose(0,2,1).shape)  # (2,4,3)\nprint(np.swapaxes(arr3, 1, 2).shape)'),
    DIVIDER,

    section(4, "Concatenate and stack",
        "| Function | Does |\n"
        "|----------|------|\n"
        "| `np.concatenate([a,b], axis=0)` | join along existing axis |\n"
        "| `np.vstack([a,b])` | stack vertically (row-wise) |\n"
        "| `np.hstack([a,b])` | stack horizontally (col-wise) |\n"
        "| `np.stack([a,b], axis=0)` | new axis — arrays must be same shape |"),
    *example('a = np.array([[1,2],[3,4]])\nb = np.array([[5,6],[7,8]])\n\nprint(np.concatenate([a, b], axis=0))  # shape (4,2)\nprint(np.concatenate([a, b], axis=1))  # shape (2,4)\nprint(np.vstack([a, b]))               # shape (4,2)\nprint(np.hstack([a, b]))               # shape (2,4)\nprint(np.stack([a, b], axis=0))        # shape (2,2,2) — new axis'),
    DIVIDER,

    section(5, "Split",
        "Inverse of stack/concatenate — divide into equal sub-arrays."),
    *example('arr = np.arange(12)\nparts = np.split(arr, 3)          # split into 3 equal parts\nfor p in parts: print(p)\n\nmat = np.arange(16).reshape(4, 4)\nrows = np.vsplit(mat, 2)          # split into 2 halves vertically\nfor r in rows: print(r)'),
    DIVIDER,

    section(6, "squeeze and expand_dims",
        "Add or remove size-1 dimensions — essential for ML model compatibility."),
    *example('a = np.array([[[1,2,3]]])   # shape (1,1,3)\nprint(a.shape)\nprint(np.squeeze(a).shape)    # remove all size-1: (3,)\nprint(np.squeeze(a, axis=0).shape)  # remove first size-1: (1,3)\n\nb = np.array([1,2,3])   # shape (3,)\nprint(np.expand_dims(b, axis=0).shape)   # (1,3)\nprint(np.expand_dims(b, axis=1).shape)   # (3,1)\nprint(b[np.newaxis, :].shape)            # same as expand_dims 0'),

    tricks([
        "`arr.reshape(-1)` is the fastest way to flatten — equivalent to `ravel()`.",
        "`np.column_stack([a, b])` stacks 1-D arrays as columns of a 2-D matrix.",
        "`np.r_[a, b]` and `np.c_[a, b]` are convenient row/column stack shorthands.",
        "`arr.T` on a 1-D array does nothing — use `arr[:, np.newaxis]` for a column vector.",
        "`np.concatenate` is the universal join — `vstack`/`hstack` are just convenience wrappers.",
    ]),

    facts([
        "`reshape` and `ravel` return views when data is C-contiguous — zero copy.",
        "A transposed array is also a view — `arr.T.base is arr` is True.",
        "`np.stack` creates a NEW axis; `np.concatenate` joins along an EXISTING axis.",
        "The `-1` in `reshape(-1, 4)` is inspired by MATLAB's `[]` placeholder.",
    ]),

    pitfalls([
        "`flatten()` always returns a copy — use `ravel()` for a view (no extra memory).",
        "`arr.T` on 1-D does nothing — 1-D arrays don't have a second axis to swap.",
        "`np.stack` requires all arrays to have the **same shape** — `concatenate` is more flexible.",
        "After reshaping, `arr.flags['C_CONTIGUOUS']` may be False — use `.copy()` if you need contiguous memory.",
    ]),

    *practice(
        warmup=[
            "Reshape `np.arange(24)` into shape `(4, 6)`, `(2, 3, 4)`, and back to `(24,)`.",
            "Transpose a 3×4 matrix and print the new shape.",
            "Flatten a 3×3 matrix two ways: `flatten()` and `ravel()`.",
        ],
        core=[
            "Stack three 1-D arrays of length 5 vertically (vstack).",
            "Stack them as columns of a 5×3 matrix (column_stack).",
            "Split a 12-element array into 4 equal parts.",
            "Add a new axis to a 1-D array to make it a column vector, then broadcast-add a row vector.",
        ],
        challenge=[
            "Prove `reshape` returns a view by modifying the reshaped array and checking the original.",
            "Reshape a (6, 4) matrix into (2, 3, 4) using only `-1` for one dimension.",
            "Stack 5 images of shape (28, 28) into a single batch array of shape (5, 28, 28).",
        ],
    ),
    solutions("""import numpy as np

arr = np.arange(24)
print(arr.reshape(4,6))
print(arr.reshape(2,3,4))
print(arr.reshape(-1))

m = np.arange(12).reshape(3,4)
print(m.T.shape)

m2 = np.arange(9).reshape(3,3)
print(m2.flatten())
print(m2.ravel())

a,b,c = np.arange(5), np.arange(5,10), np.arange(10,15)
print(np.vstack([a,b,c]))
print(np.column_stack([a,b,c]))

print(np.split(np.arange(12),4))

v = np.array([1,2,3,4,5])
col = v[:, np.newaxis]
row = np.array([10,20,30])
print(col + row)

# View check
x = np.arange(12)
y = x.reshape(3,4)
y[0,0] = 99
print(x[0])   # 99 — it's a view

# Batch images
images = [np.zeros((28,28)) for _ in range(5)]
batch = np.stack(images, axis=0)
print(batch.shape)
"""),

    quiz([
        ("`flatten()` vs `ravel()`?", "`flatten` always returns a copy; `ravel` returns a view when possible."),
        ("`np.stack` vs `np.concatenate`?", "`stack` creates a NEW axis; `concatenate` joins along an EXISTING axis."),
        ("How to make a 1-D array a column vector?", "`arr[:, np.newaxis]` → shape `(n,1)`."),
        ("Does `reshape` return a view?", "Yes, when data is C-contiguous — modifying it modifies the original."),
    ]),

    recap([
        "`reshape(rows, cols)` — use `-1` to auto-compute one dimension.",
        "`ravel()` for fast flatten view; `flatten()` for a guaranteed copy.",
        "`stack` (new axis) vs `concatenate` (existing axis).",
        "`squeeze`/`expand_dims` manage size-1 dimensions — crucial for ML pipelines.",
    ]),

    next_lesson("08", "Universal Functions (ufuncs)"),
])

print("\nNumPy Part 1 (lessons 00-07) built in", ROOT.resolve())
