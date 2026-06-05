"""NumPy notebooks Part 2 — lessons 08-14 (mathematics & analysis)."""
from _np_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, ROOT,
)

# =============================================================================
# 08 — Universal Functions (ufuncs)
# =============================================================================
build_notebook("08_Universal_Functions.ipynb", [
    banner("08", "Universal Functions (ufuncs)",
           "Element-wise functions compiled in C — the secret to NumPy's speed.",
           learn=[
               "What ufuncs are and why they are fast",
               "Math ufuncs: `sin`, `cos`, `exp`, `log`, `sqrt`",
               "Comparison and logical ufuncs",
               "Ufunc methods: `reduce`, `accumulate`, `outer`",
               "Custom ufuncs with `np.frompyfunc` and `np.vectorize`",
           ],
           prereq=["array operations"]),
    DIVIDER,

    section(1, "What is a ufunc?",
        "A **universal function** is a C-compiled loop that operates element-wise.  \n"
        "Every basic NumPy operator (`+`, `*`, etc.) is backed by a ufunc."),
    *example('import numpy as np\n\narr = np.linspace(0, np.pi, 5)\n\n# These are all ufuncs\nprint(np.sin(arr).round(4))\nprint(np.cos(arr).round(4))\nprint(np.sqrt(np.array([1,4,9,16,25])))\nprint(np.exp(np.array([0,1,2])))\nprint(np.log(np.array([1, np.e, np.e**2])).round(4))'),
    DIVIDER,

    section(2, "Common math ufuncs — reference",
        "| ufunc | Description |\n"
        "|-------|-------------|\n"
        "| `np.add / subtract / multiply / divide` | arithmetic |\n"
        "| `np.power` | element-wise power |\n"
        "| `np.sqrt / np.cbrt` | square / cube root |\n"
        "| `np.exp / np.exp2` | e^x, 2^x |\n"
        "| `np.log / np.log2 / np.log10` | natural / base-2 / base-10 log |\n"
        "| `np.sin / np.cos / np.tan` | trig (radians) |\n"
        "| `np.arcsin / np.arccos / np.arctan` | inverse trig |\n"
        "| `np.abs / np.sign` | absolute value / sign |\n"
        "| `np.floor / np.ceil / np.round` | rounding |\n"
        "| `np.maximum / np.minimum` | element-wise max/min of two arrays |"),
    *example('a = np.array([-3.7, -0.5, 0.0, 1.5, 3.7])\nprint(np.abs(a))\nprint(np.floor(a))\nprint(np.ceil(a))\nprint(np.sign(a))\nprint(np.round(a))\n\nb = np.array([1, 5, 2, 8, 3])\nc = np.array([4, 2, 7, 1, 6])\nprint(np.maximum(b, c))   # element-wise max'),
    DIVIDER,

    section(3, "Ufunc methods: `reduce` and `accumulate`",
        "Every ufunc has `.reduce` (collapse to scalar) and `.accumulate` (running result)."),
    *example('arr = np.array([1, 2, 3, 4, 5])\n\nprint(np.add.reduce(arr))       # sum: 15\nprint(np.multiply.reduce(arr))  # product: 120\nprint(np.add.accumulate(arr))   # cumulative sum: [1,3,6,10,15]\nprint(np.maximum.reduce(arr))   # max: 5'),
    DIVIDER,

    section(4, "Outer product with ufuncs",
        "`ufunc.outer(a, b)` applies the ufunc to all pairs."),
    *example('a = np.array([1, 2, 3])\nb = np.array([10, 20, 30])\n\nprint(np.add.outer(a, b))       # addition table\nprint(np.multiply.outer(a, b))  # multiplication table'),
    DIVIDER,

    section(5, "Vectorizing custom functions",
        "`np.vectorize` wraps a scalar function — convenient but not as fast as a true ufunc."),
    *example('# A pure Python function\ndef my_func(x):\n    if x < 0:\n        return -x\n    elif x < 5:\n        return x**2\n    else:\n        return x + 100\n\nvec_func = np.vectorize(my_func)\narr = np.array([-2, 0, 3, 5, 10])\nprint(vec_func(arr))\n\n# np.frompyfunc — returns object array but faster\nfunc2 = np.frompyfunc(my_func, nin=1, nout=1)\nprint(func2(arr).astype(float))'),

    tricks([
        "`np.add.reduce(arr)` is identical to `arr.sum()` — both run the same C code.",
        "`np.logaddexp(a, b)` computes `log(exp(a)+exp(b))` numerically stably — crucial in ML.",
        "`np.hypot(x, y)` computes `sqrt(x**2 + y**2)` without overflow.",
        "`out=` parameter: `np.add(a, b, out=result)` writes directly into `result` — no allocation.",
        "`np.multiply.outer(np.arange(1,10), np.arange(1,10))` generates a multiplication table.",
    ]),

    facts([
        "NumPy has over **60 built-in ufuncs** — they are the C backbone of all array math.",
        "`np.vectorize` is documented as 'primarily for convenience, not performance' — it's still a Python loop.",
        "True ufuncs support SIMD vectorisation — CPUs can process 4–8 float64 values per clock cycle.",
        "`np.add` is the ufunc behind the `+` operator — `a + b` calls `np.add(a, b)`.",
    ]),

    pitfalls([
        "`np.vectorize` looks like a ufunc but is NOT faster than a loop — use it for convenience only.",
        "`np.log(0)` returns `-inf` with a RuntimeWarning — use `np.log(np.maximum(arr, tiny))`.",
        "`np.sqrt(-1.0)` returns `nan` for float input — use `np.sqrt(-1+0j)` for complex.",
        "Trig functions work in **radians** — convert degrees with `np.deg2rad(angle)`.",
    ]),

    *practice(
        warmup=[
            "Compute sin, cos, and tan for `[0, π/6, π/4, π/3, π/2]`.",
            "Compute the element-wise maximum of two arrays.",
            "Use `np.add.accumulate` to compute a running sum.",
        ],
        core=[
            "Generate a multiplication table (10×10) using `np.multiply.outer`.",
            "Compute `exp(-x²/2) / sqrt(2π)` (Gaussian PDF) for `x ∈ [-3, 3]`.",
            "Use `np.floor`, `np.ceil`, and `np.round` on an array of floats.",
            "Vectorize a custom function that maps: negative → 0, 0–1 → x², > 1 → log(x).",
        ],
        challenge=[
            "Implement sigmoid `1/(1+e^-x)` using only ufuncs — avoid Python loops.",
            "Compute pairwise cosine similarity between 5 random unit vectors using `np.dot.outer`-style ops.",
            "Use the `out=` parameter to compute `a*b + c` into a pre-allocated array.",
        ],
    ),
    solutions("""import numpy as np

x = np.array([0, np.pi/6, np.pi/4, np.pi/3, np.pi/2])
print(np.sin(x).round(4), np.cos(x).round(4), np.tan(x).round(4))

a = np.array([1,5,2]); b = np.array([4,2,7])
print(np.maximum(a, b))

print(np.add.accumulate(np.arange(1,6)))

print(np.multiply.outer(np.arange(1,11), np.arange(1,11)))

x = np.linspace(-3, 3, 50)
gauss = np.exp(-x**2/2) / np.sqrt(2*np.pi)
print(gauss.round(4))

def custom(x):
    return np.where(x < 0, 0, np.where(x <= 1, x**2, np.log(np.maximum(x, 1e-9))))
arr = np.array([-1, 0, 0.5, 1, 2, 5])
print(custom(arr))

# Sigmoid
def sigmoid(x): return 1 / (1 + np.exp(-x))
print(sigmoid(np.array([-5,-1,0,1,5])).round(4))

# out= parameter
a = np.array([1.0,2.0,3.0]); b = np.array([4.0,5.0,6.0]); c = np.array([1.0,1.0,1.0])
result = np.empty_like(a)
np.multiply(a, b, out=result)
np.add(result, c, out=result)
print(result)
"""),

    quiz([
        ("What is a ufunc?", "A C-compiled element-wise function — fast because it avoids Python overhead."),
        ("Is `np.vectorize` as fast as a ufunc?", "No — it's a Python loop under the hood. Use for convenience, not speed."),
        ("What does `np.add.reduce(arr)` return?", "The sum of all elements — same as `arr.sum()`."),
        ("How to avoid `log(0)` warnings?", "`np.log(np.maximum(arr, 1e-300))` or `np.where(arr > 0, np.log(arr), -np.inf)`."),
    ]),

    recap([
        "Ufuncs are C-compiled element-wise functions — the core of NumPy's speed.",
        "`.reduce` collapses to scalar; `.accumulate` gives running result.",
        "`.outer(a, b)` applies ufunc to every `(a[i], b[j])` pair.",
        "`np.vectorize` is convenient, not fast — prefer broadcasting or proper ufuncs.",
    ]),

    next_lesson("09", "Aggregations and Statistics"),
])


# =============================================================================
# 09 — Aggregations & Statistics
# =============================================================================
build_notebook("09_Aggregations_Statistics.ipynb", [
    banner("09", "Aggregations and Statistics",
           "Summarise arrays fast — along any axis, with any statistic.",
           learn=[
               "Aggregation methods: `sum`, `mean`, `std`, `var`, `min`, `max`",
               "The `axis` parameter — aggregate along rows or columns",
               "Percentiles, median, and quantiles",
               "Weighted statistics and correlation",
           ],
           prereq=["ufuncs", "broadcasting"]),
    DIVIDER,

    section(1, "Basic aggregations",
        "All return a scalar by default (aggregate the entire array)."),
    *example('import numpy as np\n\nrng = np.random.default_rng(42)\ndata = rng.integers(1, 100, (4, 5))\nprint(data)\nprint("sum :", data.sum())\nprint("mean:", data.mean())\nprint("min :", data.min())\nprint("max :", data.max())\nprint("std :", data.std().round(2))\nprint("var :", data.var().round(2))'),
    DIVIDER,

    section(2, "The `axis` parameter",
        "`axis=0` aggregates along rows (result per column); `axis=1` along columns (result per row)."),
    *example('data = np.array([[1,2,3],[4,5,6],[7,8,9]])\n\nprint("col sums  (axis=0):", data.sum(axis=0))    # [12,15,18]\nprint("row sums  (axis=1):", data.sum(axis=1))    # [6,15,24]\nprint("col means (axis=0):", data.mean(axis=0))\nprint("row means (axis=1):", data.mean(axis=1))\nprint("col max   (axis=0):", data.max(axis=0))\nprint("row min   (axis=1):", data.min(axis=1))'),
    DIVIDER,

    section(3, "Index of min/max — `argmin` / `argmax`",
        "Return the index (position) of the min or max value."),
    *example('arr = np.array([3, 1, 4, 1, 5, 9, 2, 6, 5])\nprint("argmin:", arr.argmin())   # index of smallest\nprint("argmax:", arr.argmax())   # index of largest\nprint("value :", arr[arr.argmax()])\n\n# 2-D: find row and column of max\nmat = np.array([[3,8,1],[7,2,9],[4,6,5]])\nidx = np.unravel_index(mat.argmax(), mat.shape)\nprint("max at:", idx, "value:", mat[idx])'),
    DIVIDER,

    section(4, "Percentiles and quantiles",
        "`np.percentile` and `np.quantile` — robust statistics."),
    *example('data = rng.normal(100, 15, 1000)  # IQ-like scores\nprint(f"median  : {np.median(data):.2f}")\nprint(f"25th %  : {np.percentile(data, 25):.2f}")\nprint(f"75th %  : {np.percentile(data, 75):.2f}")\nprint(f"IQR     : {np.percentile(data, 75) - np.percentile(data, 25):.2f}")\nprint(f"quantile: {np.quantile(data, [0.1, 0.5, 0.9]).round(2)}")'),
    DIVIDER,

    section(5, "Correlation and covariance",
        "`np.corrcoef` computes the Pearson correlation matrix; `np.cov` computes the covariance matrix."),
    *example('x = rng.normal(0, 1, 100)\ny = 2 * x + rng.normal(0, 0.5, 100)  # y is correlated with x\n\nprint("Pearson correlation:")\nprint(np.corrcoef(x, y).round(3))\n\n# Covariance matrix\ndata_2d = np.column_stack([x, y])\nprint("Covariance matrix:")\nprint(np.cov(data_2d.T).round(3))'),
    DIVIDER,

    section(6, "Cumulative and running statistics",
        "`cumsum`, `cumprod`, `np.diff` — essential for time series."),
    *example('prices = np.array([100.0, 102.0, 99.0, 105.0, 103.0, 108.0])\nprint("cumsum  :", prices.cumsum())\nprint("diff    :", np.diff(prices))             # day-over-day change\nprint("pct chg :", np.diff(prices)/prices[:-1] * 100)  # % change'),

    tricks([
        "`data.sum(axis=0, keepdims=True)` keeps shape `(1, n)` — good for broadcasting.",
        "`np.nanmean`, `np.nansum`, etc. — ignore NaN values in aggregations.",
        "`np.median` is more robust to outliers than `np.mean`.",
        "`np.bincount(arr)` — fast integer frequency count (faster than `np.unique` for dense integers).",
        "`np.histogram(arr, bins=10)` — returns counts and bin edges.",
    ]),

    facts([
        "`np.std` computes population std by default (`ddof=0`); use `ddof=1` for sample std (like pandas).",
        "`np.median` is NOT a ufunc — it cannot use `.reduce` or `.accumulate`.",
        "NumPy uses Welford's online algorithm for mean — numerically stable for large arrays.",
        "`np.percentile` was added to NumPy in version 1.3.0 (2009).",
    ]),

    pitfalls([
        "`data.std()` uses `ddof=0` (population) — use `data.std(ddof=1)` for sample std.",
        "`np.mean(int_array)` promotes to float64 — you won't get integer overflow.",
        "`argmax` on a 2-D array without `axis=` returns the flat index — use `np.unravel_index` to convert.",
        "NaN in an array will propagate through ALL aggregations — use `np.nanmean` etc. to ignore.",
    ]),

    *practice(
        warmup=[
            "Create a 4×5 random integer array. Compute the total sum, mean, min, max.",
            "Compute the row-wise sum and the column-wise mean.",
            "Find the index of the maximum value in a 1-D array.",
        ],
        core=[
            "Find the row and column index of the maximum value in a 2-D array.",
            "Compute the 10th, 50th (median), and 90th percentiles of 500 random normal samples.",
            "Compute the Pearson correlation between two correlated arrays.",
            "Compute day-over-day price changes and percentage changes using `np.diff`.",
        ],
        challenge=[
            "Compute rolling mean of window size 3 using `np.convolve` or `np.lib.stride_tricks`.",
            "Create a normalised histogram and verify the bar areas sum to 1.",
            "Implement `zscore(arr)` using only NumPy: `(arr - mean) / std`.",
        ],
    ),
    solutions("""import numpy as np

rng = np.random.default_rng(42)
data = rng.integers(1, 100, (4,5))
print(data.sum(), data.mean(), data.min(), data.max())
print(data.sum(axis=1))   # row sums
print(data.mean(axis=0))  # col means

arr = rng.integers(1, 50, 20)
print(arr.argmax(), arr[arr.argmax()])

mat = rng.integers(1, 100, (4,4))
idx = np.unravel_index(mat.argmax(), mat.shape)
print(idx, mat[idx])

samples = rng.normal(100, 15, 500)
print(np.percentile(samples, [10,50,90]).round(2))

x = rng.normal(0,1,100); y = 2*x + rng.normal(0,0.5,100)
print(np.corrcoef(x,y).round(3))

prices = np.array([100.0,102.0,99.0,105.0,103.0,108.0])
print(np.diff(prices))
print((np.diff(prices)/prices[:-1]*100).round(2))

# zscore
def zscore(a): return (a - a.mean()) / a.std()
print(zscore(rng.normal(50, 10, 10)).round(3))

# Rolling mean (window=3)
kernel = np.ones(3) / 3
ts = rng.normal(0, 1, 20)
print(np.convolve(ts, kernel, mode='valid').round(3))
"""),

    quiz([
        ("`axis=0` vs `axis=1` in aggregations?", "`axis=0` reduces along rows → one value per column; `axis=1` reduces along columns → one value per row."),
        ("Population vs sample std?", "`np.std(ddof=0)` = population; `np.std(ddof=1)` = sample (like pandas `.std()`)."),
        ("How to find index of max in a 2-D array?", "`np.unravel_index(arr.argmax(), arr.shape)`."),
        ("How to handle NaN in aggregations?", "Use `np.nanmean`, `np.nansum`, etc."),
    ]),

    recap([
        "All aggregations support `axis=` — collapse any dimension.",
        "`argmin`/`argmax` return indices — use `unravel_index` for 2-D.",
        "`np.percentile`, `np.median` for robust statistics.",
        "`np.nanmean` etc. safely ignore NaN values.",
    ]),

    next_lesson("10", "Linear Algebra"),
])


# =============================================================================
# 10 — Linear Algebra
# =============================================================================
build_notebook("10_Linear_Algebra.ipynb", [
    banner("10", "Linear Algebra",
           "Matrix operations, decompositions, and solving systems of equations.",
           learn=[
               "Matrix multiplication and properties",
               "Determinant, trace, rank, inverse",
               "Solving linear systems: `np.linalg.solve`",
               "Eigenvalues / eigenvectors",
               "SVD and matrix norms",
           ],
           prereq=["array operations", "broadcasting"]),
    DIVIDER,

    section(1, "Matrix basics",
        "Core matrix operations — all in `np.linalg`."),
    *example('import numpy as np\n\nA = np.array([[1,2],[3,4]], dtype=float)\nB = np.array([[5,6],[7,8]], dtype=float)\n\nprint("A @ B =\\n", A @ B)          # matrix multiply\nprint("A.T =\\n", A.T)              # transpose\nprint("det(A) =", np.linalg.det(A).round(2))\nprint("trace(A) =", np.trace(A))   # sum of diagonal\nprint("rank(A) =", np.linalg.matrix_rank(A))'),
    DIVIDER,

    section(2, "Inverse and pseudo-inverse",
        "`np.linalg.inv` for square invertible matrices; `np.linalg.pinv` for any matrix."),
    *example('A = np.array([[2,1],[5,3]], dtype=float)\nA_inv = np.linalg.inv(A)\nprint("A_inv:\\n", A_inv)\nprint("A @ A_inv:\\n", (A @ A_inv).round(10))   # should be identity\n\n# Pseudo-inverse for non-square\nB = np.array([[1,2,3],[4,5,6]], dtype=float)  # 2×3\nB_pinv = np.linalg.pinv(B)\nprint("B_pinv shape:", B_pinv.shape)           # 3×2'),
    DIVIDER,

    section(3, "Solving linear systems: Ax = b",
        "`np.linalg.solve` is faster and more numerically stable than `inv(A) @ b`."),
    *example('# Solve: 2x + y = 5, 5x + 3y = 13\nA = np.array([[2,1],[5,3]], dtype=float)\nb = np.array([5, 13], dtype=float)\n\nx = np.linalg.solve(A, b)\nprint("solution x =", x)   # [2, 1]\n\n# Verify: A @ x == b\nprint("Ax =", A @ x)'),
    DIVIDER,

    section(4, "Eigenvalues and eigenvectors",
        "Essential for PCA, vibration analysis, graph theory."),
    *example('A = np.array([[4,2],[1,3]], dtype=float)\n\nvalues, vectors = np.linalg.eig(A)\nprint("eigenvalues:", values)\nprint("eigenvectors (columns):\\n", vectors)\n\n# Verify: A @ v = λ * v\nfor i in range(len(values)):\n    v = vectors[:, i]\n    lam = values[i]\n    print(f"A@v = {A@v.round(4)},  λ*v = {(lam*v).round(4)}")'),
    DIVIDER,

    section(5, "SVD and norms",
        "Singular Value Decomposition — the backbone of PCA and least-squares fitting."),
    *example('A = np.array([[1,2,3],[4,5,6]], dtype=float)\n\nU, S, Vt = np.linalg.svd(A)\nprint("U shape:", U.shape, "  S:", S.round(2), "  Vt shape:", Vt.shape)\n\n# Reconstruct A\nSigma = np.zeros_like(A)\nnp.fill_diagonal(Sigma, S)\nprint("reconstructed:\\n", (U @ Sigma @ Vt).round(8))\n\n# Norms\nprint("Frobenius norm:", np.linalg.norm(A, "fro").round(4))\nprint("2-norm        :", np.linalg.norm(A, 2).round(4))'),

    tricks([
        "`np.linalg.solve(A, b)` is preferred over `inv(A) @ b` — numerically stable + faster.",
        "`np.linalg.lstsq(A, b)` solves over-determined systems (least squares).",
        "`np.linalg.cond(A)` computes the condition number — large means near-singular.",
        "`np.outer(u, v)` == `u[:, np.newaxis] * v[np.newaxis, :]` — outer product.",
        "`np.linalg.cholesky(A)` for positive definite matrices — faster than general decomp.",
    ]),

    facts([
        "`np.linalg` wraps BLAS/LAPACK routines — the same libraries used by MATLAB.",
        "SVD is the mathematical backbone of PCA, LSA, recommendation systems, and image compression.",
        "The condition number measures how sensitive a linear system is to perturbations.",
        "`np.linalg.eig` may return complex eigenvalues for non-symmetric matrices — use `eigh` for symmetric.",
    ]),

    pitfalls([
        "Never use `inv(A) @ b` — use `np.linalg.solve(A, b)`. It's faster and more accurate.",
        "Singular matrices raise `LinAlgError` in `inv` — check `det` or `rank` first.",
        "`np.linalg.eig` eigenvectors are **columns** not rows — `vectors[:, i]` is the i-th eigenvector.",
        "Float precision: `A @ A_inv` is approximately identity, not exactly — use `np.allclose` to check.",
    ]),

    *practice(
        warmup=[
            "Compute `A @ B`, `A.T`, `det(A)`, and `trace(A)` for random 3×3 matrices.",
            "Find the inverse of a 2×2 matrix and verify `A @ A_inv ≈ I`.",
            "Compute `||v||` (2-norm) for a random vector.",
        ],
        core=[
            "Solve the 3×3 system: `3x+2y-z=1`, `2x-2y+4z=-2`, `-x+0.5y-z=0`.",
            "Find eigenvalues and eigenvectors of `[[2,1],[1,2]]`.",
            "Compute SVD of a 3×4 matrix and reconstruct the original.",
            "Check if a matrix is singular using `np.linalg.matrix_rank`.",
        ],
        challenge=[
            "Implement PCA from scratch: centre the data, compute SVD, project onto top-2 components.",
            "Solve a least-squares fit `y = ax + b` using `np.linalg.lstsq`.",
            "Compute the condition number of a near-singular matrix and explain its meaning.",
        ],
    ),
    solutions("""import numpy as np

rng = np.random.default_rng(42)
A = rng.random((3,3)); B = rng.random((3,3))
print(A @ B)
print(A.T)
print(np.linalg.det(A).round(4))
print(np.trace(A))

M = np.array([[2.0,1],[1,2]])
M_inv = np.linalg.inv(M)
print(np.allclose(M @ M_inv, np.eye(2)))

v = rng.random(5)
print(np.linalg.norm(v))

# Solve system
A3 = np.array([[3,2,-1],[2,-2,4],[-1,0.5,-1]])
b3 = np.array([1.0,-2,0])
print(np.linalg.solve(A3, b3).round(4))

# Eigenvalues
vals, vecs = np.linalg.eig(M)
print(vals, vecs)

# SVD
X = rng.random((3,4))
U,S,Vt = np.linalg.svd(X)
Sig = np.zeros_like(X)
np.fill_diagonal(Sig, S)
print(np.allclose(X, U @ Sig @ Vt))

# PCA scratch
data = rng.normal(0,1,(100,4))
data_c = data - data.mean(axis=0)
U,S,Vt = np.linalg.svd(data_c, full_matrices=False)
projected = data_c @ Vt[:2].T
print("PCA shape:", projected.shape)

# Least squares
x = np.linspace(0, 10, 50)
y = 2*x + 3 + rng.normal(0,1,50)
A_ls = np.column_stack([x, np.ones_like(x)])
result, *_ = np.linalg.lstsq(A_ls, y, rcond=None)
print("slope, intercept:", result.round(2))
"""),

    quiz([
        ("Why `solve` over `inv(A)@b`?", "Numerically more stable and faster — avoids explicitly computing the inverse."),
        ("Eigenvectors from `np.linalg.eig` are in rows or columns?", "**Columns** — `vectors[:, i]` is the i-th eigenvector."),
        ("What is SVD used for?", "PCA, dimensionality reduction, recommendation systems, least-squares fitting."),
        ("How to check if a matrix is singular?", "`np.linalg.matrix_rank(A) < A.shape[0]` or `abs(np.linalg.det(A)) < 1e-10`."),
    ]),

    recap([
        "`np.linalg.solve(A,b)` for linear systems — never `inv(A)@b`.",
        "`eig` → eigenvalues/vectors; `svd` → singular value decomposition.",
        "All linalg functions wrap BLAS/LAPACK — production-grade speed.",
        "Condition number measures numerical stability — large = bad.",
    ]),

    next_lesson("11", "Random Number Generation"),
])


# =============================================================================
# 11 — Random Numbers
# =============================================================================
build_notebook("11_Random_Numbers.ipynb", [
    banner("11", "Random Number Generation",
           "Reproducible randomness — simulations, ML, and statistics.",
           learn=[
               "The modern `default_rng` API vs legacy `np.random`",
               "Distributions: uniform, normal, integers, choice",
               "Seeds and reproducibility",
               "Monte Carlo simulation example",
               "Shuffling and sampling",
           ],
           prereq=["array creation"]),
    DIVIDER,

    section(1, "Modern API: `np.random.default_rng`",
        "Always use `default_rng` — it's thread-safe, reproducible, and uses the better PCG64 algorithm."),
    *example('import numpy as np\n\n# Create a seeded generator\nrng = np.random.default_rng(seed=42)\n\n# Uniform [0, 1)\nprint(rng.random(5))\n\n# Random integers [low, high)\nprint(rng.integers(1, 7, size=10))   # like rolling a die\n\n# Normal distribution\nprint(rng.normal(loc=0, scale=1, size=5).round(3))'),
    DIVIDER,

    section(2, "Common distributions",
        "| Method | Distribution |\n"
        "|--------|--------------|\n"
        "| `rng.random(n)` | Uniform [0,1) |\n"
        "| `rng.uniform(low, high, n)` | Uniform [low, high) |\n"
        "| `rng.normal(mu, sigma, n)` | Gaussian |\n"
        "| `rng.integers(low, high, n)` | Discrete uniform |\n"
        "| `rng.exponential(scale, n)` | Exponential |\n"
        "| `rng.poisson(lam, n)` | Poisson |\n"
        "| `rng.binomial(n, p, size)` | Binomial |\n"
        "| `rng.choice(arr, size, replace)` | Random sampling |"),
    *example('rng = np.random.default_rng(1)\nprint(rng.uniform(10, 20, 5))\nprint(rng.normal(100, 15, 5).round(1))  # IQ-like\nprint(rng.exponential(2.0, 5).round(3))\nprint(rng.poisson(5.0, 10))\nprint(rng.binomial(10, 0.5, 5))'),
    DIVIDER,

    section(3, "Shuffle and choice",
        "Shuffle in-place or sample from a population."),
    *example('rng = np.random.default_rng(7)\n\narr = np.arange(10)\nrng.shuffle(arr)        # in-place shuffle\nprint("shuffled:", arr)\n\n# permutation — returns new shuffled copy\nprint(rng.permutation(10))\n\n# sample without replacement\npop = np.array(["Alice","Bob","Cara","Dan","Eve","Frank"])\nprint(rng.choice(pop, size=3, replace=False))\n\n# sample with replacement\nprint(rng.choice([1,2,3,4,5,6], size=10, replace=True))'),
    DIVIDER,

    section(4, "Reproducibility — seeds",
        "Same seed → same sequence. Critical for ML experiments."),
    *example('# Always same result\nfor _ in range(3):\n    rng = np.random.default_rng(seed=42)\n    print(rng.integers(0, 100, 5))'),
    DIVIDER,

    section(5, "Monte Carlo — estimate π",
        "A classic simulation: randomly throw darts, count those inside the unit circle."),
    *example('rng = np.random.default_rng(42)\nn = 1_000_000\n\n# Random points in [-1,1] × [-1,1]\nx = rng.uniform(-1, 1, n)\ny = rng.uniform(-1, 1, n)\n\n# Points inside the unit circle\ninside = x**2 + y**2 <= 1\n\n# Area of circle / area of square = π/4\npi_estimate = 4 * inside.mean()\nprint(f"Estimated π = {pi_estimate:.5f}")\nprint(f"True      π = {np.pi:.5f}")'),

    tricks([
        "`rng = np.random.default_rng(42)` — create once at the top of a script.",
        "`np.random.seed(42)` (legacy) sets a global state — prefer `default_rng` which is instance-based.",
        "`rng.permutation(arr)` returns a new shuffled copy; `rng.shuffle(arr)` is in-place.",
        "`rng.standard_normal(n)` is slightly faster than `rng.normal(0, 1, n)`.",
        "For reproducible ML: save the rng state with `rng.bit_generator.state`.",
    ]),

    facts([
        "NumPy's `default_rng` uses **PCG64** (Permuted Congruential Generator) — passes all randomness tests.",
        "The legacy `np.random.seed()` sets a global Mersenne Twister state — not thread-safe.",
        "Monte Carlo methods were named after the Monaco casino — they rely on random sampling.",
        "`np.random.default_rng` was introduced in NumPy 1.17 (2019).",
    ]),

    pitfalls([
        "Using `np.random.seed()` in multi-threaded code causes race conditions — use `default_rng` per thread.",
        "Re-creating `default_rng(seed)` every call gives the same sequence — create it once globally.",
        "`rng.shuffle` modifies in-place and returns None — don't assign it.",
        "Float randomness never exactly repeats across NumPy versions — for exact reproducibility, pickle the generator state.",
    ]),

    *practice(
        warmup=[
            "Create a seeded `default_rng(99)` and generate 10 random floats in [0,1).",
            "Roll a fair die 1000 times and count each face.",
            "Sample 5 names from a list without replacement.",
        ],
        core=[
            "Simulate 10 000 coin flips (binomial n=1, p=0.5). Compute the fraction of heads.",
            "Generate 1000 normal samples with μ=70, σ=10. Verify mean and std.",
            "Simulate 10 000 throws of two dice; compute P(sum=7).",
            "Shuffle a deck of 52 cards (represented as integers 1–52).",
        ],
        challenge=[
            "Monte Carlo estimate of π using 5 000 000 samples. Report error vs true π.",
            "Bootstrap confidence interval: resample a dataset 10 000 times, compute mean each time, give 95% CI.",
            "Simulate a random walk of 10 000 steps ±1. Plot the path (or print first 20 values).",
        ],
    ),
    solutions("""import numpy as np

rng = np.random.default_rng(99)
print(rng.random(10))

rng2 = np.random.default_rng(1)
dice = rng2.integers(1, 7, 1000)
for face in range(1, 7):
    print(f"{face}: {(dice==face).sum()}")

names = np.array(["Alice","Bob","Cara","Dan","Eve"])
print(rng2.choice(names, 5, replace=False))

coins = rng2.integers(0, 2, 10000)
print("heads:", coins.mean())

normal = rng2.normal(70, 10, 1000)
print(f"mean={normal.mean():.2f}  std={normal.std():.2f}")

d1 = rng2.integers(1, 7, 10000); d2 = rng2.integers(1, 7, 10000)
print("P(sum=7):", ((d1+d2)==7).mean())

deck = np.arange(1, 53)
rng2.shuffle(deck); print(deck[:10])

# Monte Carlo pi
n = 5_000_000
x = rng2.uniform(-1,1,n); y = rng2.uniform(-1,1,n)
pi_est = 4 * (x**2+y**2 <= 1).mean()
print(f"π estimate={pi_est:.5f}  error={abs(pi_est-np.pi):.5f}")

# Bootstrap CI
data = rng2.normal(100, 15, 50)
boot_means = [rng2.choice(data, len(data), replace=True).mean() for _ in range(10000)]
boot_arr = np.array(boot_means)
print(f"95% CI: [{np.percentile(boot_arr,2.5):.2f}, {np.percentile(boot_arr,97.5):.2f}]")

# Random walk
steps = rng2.choice([-1,1], 10000)
walk = np.cumsum(steps)
print("First 20 steps:", walk[:20])
"""),

    quiz([
        ("Modern way to create a reproducible generator?", "`rng = np.random.default_rng(seed=42)`."),
        ("Difference `shuffle` vs `permutation`?", "`shuffle` is in-place; `permutation` returns a new shuffled copy."),
        ("Why avoid `np.random.seed` in threaded code?", "It's global state — not thread-safe, can cause race conditions."),
        ("What algorithm does `default_rng` use?", "PCG64 — faster and higher quality than Mersenne Twister."),
    ]),

    recap([
        "Always `np.random.default_rng(seed)` — not the legacy `np.random.seed()`.",
        "Many distributions: `random`, `normal`, `integers`, `choice`, `exponential`.",
        "Monte Carlo = simulate many random trials → estimate probability by counting.",
        "Bootstrap = resample with replacement → estimate sampling distribution.",
    ]),

    next_lesson("12", "Sorting and Searching"),
])


# =============================================================================
# 12 — Sorting & Searching
# =============================================================================
build_notebook("12_Sorting_Searching.ipynb", [
    banner("12", "Sorting and Searching",
           "Find, sort, and filter values efficiently.",
           learn=[
               "`np.sort` and `ndarray.sort` — sort along any axis",
               "`np.argsort` — return sorted indices",
               "`np.searchsorted` — binary search in sorted arrays",
               "`np.unique`, `np.where`, `np.nonzero`",
               "Partial sort with `np.partition`",
           ],
           prereq=["indexing", "aggregations"]),
    DIVIDER,

    section(1, "`np.sort` vs `arr.sort`",
        "`np.sort(arr)` returns a sorted copy; `arr.sort()` sorts in-place (returns None)."),
    *example('import numpy as np\n\nrng = np.random.default_rng(42)\narr = rng.integers(0, 100, 8)\nprint("original:", arr)\nprint("sorted   :", np.sort(arr))        # copy, ascending\nprint("descending:", np.sort(arr)[::-1]) # reverse the copy\n\n# 2-D sort — along rows (axis=1) or columns (axis=0)\nmat = rng.integers(0, 10, (3, 4))\nprint("row-sort (axis=1):\\n", np.sort(mat, axis=1))\nprint("col-sort (axis=0):\\n", np.sort(mat, axis=0))'),
    DIVIDER,

    section(2, "`argsort` — sorted indices",
        "Returns the indices that would sort the array — powerful for indirect sorting."),
    *example('scores = np.array([88, 72, 91, 66, 84])\nnames  = np.array(["Alice","Bob","Cara","Dan","Eve"])\n\nidx = np.argsort(scores)           # ascending index\nprint("rank order:", names[idx])\n\nidx_desc = np.argsort(scores)[::-1]  # descending\nprint("top to bottom:", names[idx_desc])\nprint("scores      :", scores[idx_desc])'),
    DIVIDER,

    section(3, "`np.unique`",
        "Find unique values, their counts, and reconstruction indices."),
    *example('arr = np.array([3,1,4,1,5,9,2,6,5,3,5])\n\nprint(np.unique(arr))                        # sorted unique values\nvals, counts = np.unique(arr, return_counts=True)\nprint("values:", vals, "\\ncounts:", counts)\n\n# Unique rows of a 2-D array\nmat = np.array([[1,2],[3,4],[1,2],[5,6]])\nprint(np.unique(mat, axis=0))'),
    DIVIDER,

    section(4, "`np.searchsorted` — binary search",
        "Find the insertion index for a value in a sorted array — O(log n)."),
    *example('sorted_arr = np.array([10, 20, 30, 40, 50])\nprint(np.searchsorted(sorted_arr, 25))    # insert 25 before index 2\nprint(np.searchsorted(sorted_arr, 30))    # side="left" → 2\nprint(np.searchsorted(sorted_arr, 30, side="right"))   # → 3\n\n# Batch lookup\nvalues = np.array([5, 25, 35, 55])\nprint(np.searchsorted(sorted_arr, values))'),
    DIVIDER,

    section(5, "`np.where` and `np.nonzero`",
        "`np.where(cond, a, b)` — ternary replace; `np.where(cond)` / `np.nonzero` — find indices."),
    *example('arr = np.array([3, -1, 4, -1, 5, 9, -2, 6])\n\n# Ternary: replace negative with 0\nprint(np.where(arr < 0, 0, arr))\n\n# Find indices of negatives\nprint(np.where(arr < 0))       # tuple of arrays, one per dimension\nprint(np.nonzero(arr < 0))     # same result\n\n# Use indices for fancy indexing\nneg_idx = np.where(arr < 0)[0]\nprint("negative values:", arr[neg_idx])'),
    DIVIDER,

    section(6, "`np.partition` — partial sort",
        "Get the k smallest without fully sorting — O(n) vs O(n log n)."),
    *example('arr = np.array([3, 1, 4, 1, 5, 9, 2, 6])\n\n# Partition at index 3: 3 smallest on the left, rest on right (unsorted)\npartitioned = np.partition(arr, 3)\nprint("partitioned:", partitioned)\nprint("3 smallest :", np.sort(partitioned[:3]))   # sort the 3 smallest\nprint("argpartition:", np.argsort(arr)[:3])       # indices of 3 smallest'),

    tricks([
        "`names[np.argsort(scores)[::-1]]` — sort names by scores descending.",
        "`np.partition(arr, -k)[-k:]` — get the k largest (unsorted).",
        "`np.sort(arr, kind='stable')` — stable sort preserves relative order of equal elements.",
        "`np.lexsort((b, a))` — sort by `a` first, then `b` as tiebreaker (keys are last-to-first).",
    ]),

    facts([
        "NumPy's default sort algorithm is `quicksort` — O(n log n) average.",
        "`np.partition` uses `introselect` — O(n) average for the k-th element.",
        "`np.argsort` is how you implement *indirect sorting* — sort one array by the order of another.",
        "`np.searchsorted` uses binary search — O(log n) vs O(n) for linear scan.",
    ]),

    pitfalls([
        "`arr.sort()` returns None — don't assign it: `sorted_arr = arr.sort()` gives `None`.",
        "`np.sort(arr)[::-1]` creates TWO copies — use `np.sort(arr, axis=None)[::-1]` carefully.",
        "`np.where(cond)` with one argument returns a **tuple** of index arrays — `[0]` to get the array.",
        "`np.searchsorted` requires the array to be **sorted** — unsorted input gives wrong results.",
    ]),

    *practice(
        warmup=[
            "Sort a 1-D array ascending and descending without modifying the original.",
            "Find the indices that sort a score array; use them to sort a names array.",
            "Find all unique values in an array and their counts.",
        ],
        core=[
            "Sort a 4×4 matrix along each row.",
            "Binary search: find insertion index for value 42 in a sorted array.",
            "Use `np.where` to replace all values < 0 with -1 and > 0 with 1 (sign function).",
            "Use `np.partition` to get the 3 smallest values from a 20-element array.",
        ],
        challenge=[
            "Sort a structured dataset (2 arrays: names + scores) by score using `argsort`.",
            "Implement `np.argsort` manually using only `np.sort` and `np.searchsorted`.",
            "Use `np.lexsort` to sort by two columns: primary = dept, secondary = salary.",
        ],
    ),
    solutions("""import numpy as np

rng = np.random.default_rng(42)
arr = rng.integers(0, 100, 10)
print(np.sort(arr))          # ascending copy
print(np.sort(arr)[::-1])    # descending copy

scores = np.array([88,72,91,66,84])
names  = np.array(["A","B","C","D","E"])
idx = np.argsort(scores)[::-1]
print(names[idx], scores[idx])

vals, cnts = np.unique(arr, return_counts=True)
print(vals, cnts)

mat = rng.integers(0,10,(4,4))
print(np.sort(mat, axis=1))

s = np.array([10,20,30,40,50])
print(np.searchsorted(s, 42))

arr2 = rng.integers(-5, 5, 20)
print(np.where(arr2 < 0, -1, np.where(arr2 > 0, 1, 0)))

big = rng.integers(0, 100, 20)
print(np.sort(np.partition(big, 3)[:3]))

# lexsort
dept   = np.array(["Eng","HR","Eng","Sales","HR"])
salary = np.array([70000,50000,80000,60000,55000])
idx = np.lexsort((salary, dept))   # sort by dept first, then salary
print(dept[idx], salary[idx])
"""),

    quiz([
        ("`np.sort(arr)` vs `arr.sort()`?", "`np.sort` returns a copy; `arr.sort()` is in-place and returns None."),
        ("What does `argsort` return?", "The indices that would sort the array."),
        ("When must `searchsorted` input be sorted?", "Always — it uses binary search which requires sorted input."),
        ("What is `np.partition` faster than `sort` for?", "Getting the k smallest elements — O(n) vs O(n log n)."),
    ]),

    recap([
        "`np.sort` (copy) vs `arr.sort()` (in-place) — never assign in-place result.",
        "`argsort` → sorted indices → use for indirect sorting (sort B by A).",
        "`searchsorted` → O(log n) binary search in sorted arrays.",
        "`partition` → O(n) partial sort — use for top-k problems.",
    ]),

    next_lesson("13", "Fancy Indexing and Boolean Masking"),
])


# =============================================================================
# 13 — Fancy Indexing & Boolean Masking (advanced)
# =============================================================================
build_notebook("13_Fancy_Indexing.ipynb", [
    banner("13", "Fancy Indexing and Boolean Masking (Advanced)",
           "Select, modify, and extract arbitrary elements with precision.",
           learn=[
               "Advanced fancy indexing patterns",
               "`np.take` and `np.put`",
               "Masking with `np.ma` (masked arrays)",
               "Combining boolean conditions",
               "`np.select` — multi-condition replacement",
           ],
           prereq=["indexing & slicing", "sorting"]),
    DIVIDER,

    section(1, "Fancy indexing recap + 2-D patterns",
        "Pass arrays of indices to select arbitrary elements."),
    *example('import numpy as np\n\nmat = np.arange(1, 26).reshape(5, 5)\nprint(mat)\n\n# Select specific rows\nprint(mat[[0, 2, 4]])          # rows 0, 2, 4\n\n# Select specific elements (paired indices)\nrows = np.array([0, 1, 2, 3, 4])\ncols = np.array([0, 1, 2, 3, 4])\nprint(mat[rows, cols])   # diagonal: [1, 7, 13, 19, 25]\n\n# Select off-diagonal\nprint(mat[[0,1,2], [4,3,2]])   # top-right triangle'),
    DIVIDER,

    section(2, "`np.take` and `np.put`",
        "Take and put by flat index — cleaner than fancy indexing for 1-D ops."),
    *example('arr = np.array([10, 20, 30, 40, 50])\nprint(np.take(arr, [0, 2, 4]))    # equivalent to arr[[0,2,4]]\n\nmat = np.arange(12).reshape(3, 4)\n# Take along axis\nprint(np.take(mat, [0, 2], axis=0))  # rows 0 and 2\nprint(np.take(mat, [1, 3], axis=1))  # cols 1 and 3\n\n# Put — set values at indices\narr2 = np.zeros(8, dtype=int)\nnp.put(arr2, [1, 3, 5], [100, 200, 300])\nprint(arr2)'),
    DIVIDER,

    section(3, "Combining boolean conditions",
        "All the boolean operators — and compound patterns."),
    *example('rng = np.random.default_rng(42)\narr = rng.integers(-10, 11, 20)\nprint(arr)\n\n# AND\nprint(arr[(arr > 0) & (arr % 2 == 0)])    # positive even\n\n# OR\nprint(arr[(arr < -5) | (arr > 5)])         # extremes\n\n# NOT\nprint(arr[~(arr == 0)])                    # no zeros\n\n# Combine 3 conditions\nprint(arr[(arr >= -3) & (arr <= 3) & (arr != 0)])'),
    DIVIDER,

    section(4, "`np.select` — multi-condition replacement",
        "Like a vectorised `if/elif/else` chain."),
    *example('arr = np.array([-5, -2, 0, 3, 7, 12])\n\nconditions = [\n    arr < 0,\n    arr == 0,\n    arr < 5,\n]\nchoices = [\n    "negative",\n    "zero",\n    "small positive",\n]\nresult = np.select(conditions, choices, default="large positive")\nprint(result)'),
    DIVIDER,

    section(5, "Masked arrays — `np.ma`",
        "Mark invalid/missing values without removing them."),
    *example('data = np.array([1.0, -999.0, 3.0, -999.0, 5.0])\nmask = data == -999\n\nma = np.ma.array(data, mask=mask)\nprint(ma)             # masked values shown as --\nprint(ma.mean())      # ignores masked values\nprint(ma.filled(0))   # replace masked with 0'),

    tricks([
        "`np.ix_([0,2], [1,3])` creates an open mesh for selecting a sub-block with fancy indexing.",
        "`mat[np.ix_([0,2],[1,3])]` selects rows {0,2} × cols {1,3} — a 2×2 sub-matrix.",
        "`np.where(arr > 0)[0]` gives indices of positives — chain with fancy indexing.",
        "`np.any(arr > 0, axis=1)` — True for rows that contain at least one positive.",
        "`np.all(arr > 0, axis=1)` — True for rows that are ALL positive.",
    ]),

    facts([
        "`np.ix_` creates open mesh indices — an elegant alternative to broadcasting for selecting blocks.",
        "Masked arrays (`np.ma`) are not the same as NaN — they carry an explicit boolean mask.",
        "`np.select` is essentially `np.where` generalised to N conditions.",
        "Boolean arrays in NumPy are stored as `uint8` under the hood — 1 byte per True/False.",
    ]),

    pitfalls([
        "Fancy indexing always returns a **copy** — modifying the result does NOT change the original.",
        "`mat[rows, cols]` selects paired elements, NOT the sub-matrix `rows × cols` — use `np.ix_` for that.",
        "`&` vs `and`: always use `&`, `|`, `~` for boolean arrays — `and`/`or` don't work element-wise.",
        "`np.ma` operations can be slower than masking manually — use for convenience, not tight loops.",
    ]),

    *practice(
        warmup=[
            "Select the diagonal of a 5×5 matrix using paired fancy indexing.",
            "From a 1-D array, select elements at indices 1, 3, 5.",
            "Keep only even numbers from an array using a boolean mask.",
        ],
        core=[
            "Use `np.ix_` to select the 3×3 top-left sub-matrix of a 5×5 matrix.",
            "Use `np.select` to categorise numbers: <0='neg', 0='zero', >0='pos'.",
            "Use `np.put` to zero out 5 specific positions in an array.",
            "Use `np.any` and `np.all` to find rows where all values are positive.",
        ],
        challenge=[
            "Create a masked array from sensor data where values == -9999 are missing. Compute mean ignoring mask.",
            "Select all elements that are simultaneously positive and in the top-25th percentile.",
            "Implement `np.where(cond, a, b)` manually using only boolean indexing and array assignment.",
        ],
    ),
    solutions("""import numpy as np

mat = np.arange(1,26).reshape(5,5)
idx = np.arange(5)
print(mat[idx, idx])   # diagonal

arr = np.arange(10)
print(arr[[1,3,5]])
print(arr[arr % 2 == 0])

sub = mat[np.ix_([0,1,2],[0,1,2])]
print(sub)

arr2 = np.array([-5,-2,0,3,7,12])
conds = [arr2 < 0, arr2 == 0, arr2 > 0]
choices = ["neg","zero","pos"]
print(np.select(conds, choices))

arr3 = np.zeros(10, dtype=int)
np.put(arr3, [1,3,5,7,9], 0)
print(arr3)

rng = np.random.default_rng(1)
m2 = rng.integers(-5,5,(4,4))
print(np.all(m2 > 0, axis=1))
print(np.any(m2 > 0, axis=1))

data = np.array([1.0,-9999,3.0,-9999,5.0])
ma = np.ma.array(data, mask=(data==-9999))
print(ma.mean())

# np.where manually
arr4 = rng.integers(-5,5,10)
result = np.empty(len(arr4), dtype=object)
result[arr4 < 0] = "neg"; result[arr4 == 0] = "zero"; result[arr4 > 0] = "pos"
print(result)
"""),

    quiz([
        ("`mat[[0,1],[0,1]]` selects what?", "Paired elements: (0,0) and (1,1) — not a 2×2 block."),
        ("How to select a block of rows AND columns?", "`mat[np.ix_([r0,r1], [c0,c1])]` — open mesh indexing."),
        ("`np.any` vs `np.all`?", "`any` → at least one True; `all` → every element True."),
        ("Does fancy indexing return a view?", "No — always a copy."),
    ]),

    recap([
        "Fancy indexing: `arr[[i,j,k]]` — always a copy.",
        "`np.ix_` for block selection; paired indices for diagonal/off-diagonal.",
        "`np.select` → multi-condition vectorised if/elif/else.",
        "`np.ma` masked arrays — carry an explicit boolean mask for invalid values.",
    ]),

    next_lesson("14", "File IO and Structured Arrays"),
])


# =============================================================================
# 14 — File I/O & Structured Arrays
# =============================================================================
build_notebook("14_File_IO.ipynb", [
    banner("14", "File I/O and Structured Arrays",
           "Save arrays to disk and work with heterogeneous data.",
           learn=[
               "Save and load: `np.save`, `np.savez`, `np.savetxt`",
               "Structured arrays — one array, multiple named fields with different dtypes",
               "Record arrays — structured arrays with attribute access",
               "Memory-mapped files for huge arrays",
           ],
           prereq=["data types", "indexing"]),
    DIVIDER,

    section(1, "Saving and loading arrays",
        "Three formats: binary `.npy`, compressed `.npz`, text `.txt` / `.csv`."),
    *example('import numpy as np\n\narr = np.arange(12).reshape(3, 4)\n\n# Binary — fast, lossless\nnp.save("array.npy", arr)\nloaded = np.load("array.npy")\nprint(loaded)\n\n# Compressed — multiple arrays\na = np.array([1,2,3]); b = np.array([4,5,6])\nnp.savez("arrays.npz", x=a, y=b)\ndata = np.load("arrays.npz")\nprint(data["x"], data["y"])\n\n# Text — human-readable CSV\nnp.savetxt("array.csv", arr, delimiter=",", fmt="%d")\nloaded2 = np.loadtxt("array.csv", delimiter=",")\nprint(loaded2)'),
    DIVIDER,

    section(2, "Structured arrays",
        "A single array with named fields — each field can have a different dtype."),
    *example('# Define a dtype with named fields\ndt = np.dtype([\n    ("name",   "U20"),      # Unicode string, max 20 chars\n    ("age",    np.int32),\n    ("salary", np.float64),\n])\n\npeople = np.array([\n    ("Alice", 25, 70000.0),\n    ("Bob",   30, 50000.0),\n    ("Cara",  22, 80000.0),\n], dtype=dt)\n\nprint(people)\nprint(people["name"])     # access by field name\nprint(people["salary"])'),
    DIVIDER,

    section(3, "Indexing structured arrays",
        "Row indexing + field access combined."),
    *example('# Row indexing\nprint(people[0])              # first person\nprint(people[[0, 2]])         # first and third\n\n# Field access + boolean mask\nprint(people[people["salary"] > 60000]["name"])\n\n# Sort by salary\nidx = np.argsort(people["salary"])[::-1]\nprint(people[idx])'),
    DIVIDER,

    section(4, "Record arrays — attribute access",
        "`np.rec.array` wraps structured arrays for dot-notation access."),
    *example('rec = np.rec.array([\n    ("Alice", 25, 70000.0),\n    ("Bob",   30, 50000.0),\n], dtype=dt)\n\n# Attribute access instead of string indexing\nprint(rec.name)\nprint(rec.salary)\nprint(rec.age.mean())'),
    DIVIDER,

    section(5, "Memory-mapped files",
        "Work with arrays larger than RAM by mapping them to disk."),
    *example('# Create a huge array on disk without loading it\nnp.save("big.npy", np.zeros((1000, 1000), dtype=np.float32))\n\n# Memory-map for read-only access (only loads what you need)\nmmapped = np.load("big.npy", mmap_mode="r")\nprint("Shape:", mmapped.shape)\nprint("Loaded slice:", mmapped[0, :5])   # reads only this slice'),

    tricks([
        "`np.savez_compressed` applies gzip — 2–5× smaller than `savez` for compressible data.",
        "`np.loadtxt` is slow for large CSVs — use pandas `read_csv` with `to_numpy()` instead.",
        "Structured array fields can be accessed like a dict: `arr['field']` or like an attribute on `recarray`.",
        "`np.lib.recfunctions.append_fields(arr, 'bonus', values)` adds a new field to a structured array.",
    ]),

    facts([
        "`.npy` binary format was defined in NEP 1 (2007) — simple magic bytes + shape + dtype header.",
        "Memory-mapped files let you process terabyte arrays on a laptop — only accessed pages load into RAM.",
        "Structured arrays predate pandas — they were NumPy's original way to handle tabular data.",
        "`.npz` is just a `.zip` file of `.npy` files — you can open it with any zip utility.",
    ]),

    pitfalls([
        "`np.savetxt` loses dtype info — floats become strings, structure is lost. Use `.npy` for data you'll reload.",
        "Structured arrays require all rows to have the same fields — no missing values.",
        "Memory-mapped arrays opened with `mmap_mode='r'` are read-only — use `'r+'` for read-write.",
        "`np.loadtxt` skips rows with the wrong number of columns silently — always check shape after loading.",
    ]),

    *practice(
        warmup=[
            "Save a 3×4 float array to `.npy` and reload it. Verify it's identical.",
            "Save two arrays under keys `'x'` and `'y'` in an `.npz` file; reload both.",
            "Save a matrix as a CSV with `savetxt`; reload with `loadtxt`.",
        ],
        core=[
            "Create a structured array of 5 employees with fields `name`, `dept`, `salary`, `score`.",
            "Filter the structured array to show only employees with salary > 60 000.",
            "Sort the structured array by `score` descending.",
            "Convert the structured array to a record array and access fields as attributes.",
        ],
        challenge=[
            "Create a 10 000×10 000 float32 array, save it with `np.save`, then load it in `mmap_mode='r'` and compute the mean of a slice without loading the whole file.",
            "Add a `grade` field to an existing structured array using `np.lib.recfunctions`.",
            "Benchmark `np.save`/`np.load` vs `np.savetxt`/`np.loadtxt` for a 1000×1000 array.",
        ],
    ),
    solutions("""import numpy as np

arr = np.arange(12, dtype=float).reshape(3,4)
np.save("arr.npy", arr)
print(np.allclose(np.load("arr.npy"), arr))

a = np.array([1,2,3]); b = np.array([4,5,6])
np.savez("ab.npz", x=a, y=b)
d = np.load("ab.npz"); print(d["x"], d["y"])

np.savetxt("mat.csv", arr, delimiter=",")
print(np.loadtxt("mat.csv", delimiter=","))

dt = np.dtype([("name","U20"),("dept","U10"),("salary",np.float64),("score",np.int32)])
emp = np.array([
    ("Alice","Eng",70000,88),("Bob","HR",50000,72),("Cara","Eng",80000,91),
    ("Dan","Sales",60000,66),("Eve","HR",55000,84),
], dtype=dt)

print(emp[emp["salary"] > 60000]["name"])
print(emp[np.argsort(emp["score"])[::-1]])

rec = np.rec.array(emp)
print(rec.salary.mean())

# mmap
big = np.zeros((1000,100), dtype=np.float32)
np.save("big.npy", big)
mm = np.load("big.npy", mmap_mode="r")
print(mm.shape, mm[0,:5])
"""),

    quiz([
        ("Best format to save a NumPy array?", "`.npy` binary — lossless, fast, preserves dtype and shape."),
        ("What is a structured array?", "An array with named fields of different dtypes — like a table."),
        ("What is mmap_mode used for?", "Loading arrays larger than RAM — only accessed pages enter memory."),
        ("`.npz` is actually what?", "A ZIP archive containing one or more `.npy` files."),
    ]),

    recap([
        "`np.save`/`np.load` — fast binary round-trip for single arrays.",
        "`np.savez` — save multiple arrays to one file.",
        "Structured arrays — typed tabular data in a single ndarray.",
        "Memory mapping — process arrays larger than RAM via `mmap_mode`.",
    ]),

    next_lesson("15", "Performance and Vectorisation"),
])

print("\nNumPy Part 2 (lessons 08-14) built in", ROOT.resolve())
