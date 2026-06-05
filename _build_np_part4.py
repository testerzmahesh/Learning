"""NumPy notebooks Part 4 — lesson 20 Mega Practice."""
from _np_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, ROOT,
)

# =============================================================================
# 20 — Mega Practice
# =============================================================================
build_notebook("20_Mega_Practice.ipynb", [
    banner("20", "Mega Practice — Full NumPy Workout",
           "50+ problems across every NumPy topic — prove you've mastered it all.",
           learn=[
               "Consolidate every concept from notebooks 01–19",
               "Multi-step problems that chain multiple techniques",
               "Real-world mini-projects",
           ],
           prereq=["all NumPy notebooks 01–19"]),

    md("## How to use this notebook\n"
       "- Work through each section **without looking at the solution** first.\n"
       "- Click the **▶ Solution** block only after you've attempted the problem.\n"
       "- The problems are tagged: 🟢 Easy · 🟡 Medium · 🔴 Hard\n"
       "- Aim to complete the 🟢 and 🟡 problems without help, and attempt the 🔴 ones.\n"),
    DIVIDER,

    # ---- Section A: Array Creation & Manipulation ----
    section("A", "Array Creation & Manipulation",
        "Covers: `zeros`, `ones`, `arange`, `linspace`, `reshape`, `stack`, `tile`, `repeat`."),

    code("import numpy as np\nrng = np.random.default_rng(42)\n# Work below\n"),

    md("### 🟢 A1 — 5×5 Identity\nCreate a 5×5 identity matrix **without** using `np.eye`."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nm = np.zeros((5,5)); np.fill_diagonal(m, 1); print(m)\n```\n\n</details>")],

    md("### 🟢 A2 — Checkerboard\nCreate an 8×8 array of 0s and 1s in a checkerboard pattern."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\ncb = np.zeros((8,8),dtype=int)\ncb[1::2,::2] = 1; cb[::2,1::2] = 1\nprint(cb)\n```\n\n</details>")],

    md("### 🟢 A3 — Linspace round-trip\nGenerate 100 equally-spaced points between 0 and 2π. Compute their sines."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nprint(np.sin(np.linspace(0, 2*np.pi, 100)).round(4))\n```\n\n</details>")],

    md("### 🟡 A4 — Tile trick\nCreate the array `[1,2,3,1,2,3,1,2,3]` using `np.tile`."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nprint(np.tile([1,2,3], 3))\n```\n\n</details>")],

    md("### 🟡 A5 — Outer addition table\nCreate the 5×5 addition table (row+col) using `np.add.outer`."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nprint(np.add.outer(np.arange(1,6), np.arange(1,6)))\n```\n\n</details>")],

    md("### 🔴 A6 — Block matrix\nBuild a 6×6 block matrix `[[A, B], [B.T, C]]` where A=ones(3,3), B=eye(3), C=zeros(3,3)."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nA=np.ones((3,3)); B=np.eye(3); C=np.zeros((3,3))\nprint(np.block([[A,B],[B.T,C]]))\n```\n\n</details>")],
    DIVIDER,

    # ---- Section B: Indexing & Slicing ----
    section("B", "Indexing & Slicing",
        "Covers: basic, fancy, boolean, np.where, views vs copies."),

    code("import numpy as np\nrng = np.random.default_rng(0)\narr = rng.integers(0, 50, 20)\nmat = rng.integers(0, 10, (5,5))\nprint('arr:', arr)\nprint('mat:\\n', mat)\n"),

    md("### 🟢 B1 — Every other\nSelect every other element of `arr` starting at index 1."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nprint(arr[1::2])\n```\n\n</details>")],

    md("### 🟢 B2 — Elements > 25\nExtract all elements of `arr` greater than 25."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nprint(arr[arr > 25])\n```\n\n</details>")],

    md("### 🟡 B3 — Replace negatives\nCreate a copy of `arr` where values < 10 are replaced with 0."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nclean = np.where(arr < 10, 0, arr)\nprint(clean)\n```\n\n</details>")],

    md("### 🟡 B4 — Row with max sum\nFind the row of `mat` with the largest sum."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nidx = mat.sum(axis=1).argmax()\nprint(f'Row {idx}: {mat[idx]}')\n```\n\n</details>")],

    md("### 🔴 B5 — Sub-block indexing\nSelect the 3×3 sub-matrix at rows {1,3,4} and cols {0,2,4} of `mat`."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nprint(mat[np.ix_([1,3,4],[0,2,4])])\n```\n\n</details>")],

    md("### 🔴 B6 — View or copy?\nExplain and demonstrate (code) whether `mat[1:3, 1:3]` is a view."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nv = mat[1:3,1:3]\nprint('view?', v.base is mat)   # True — slices are views\nv[0,0] = 99\nprint(mat[1,1])   # 99 — original modified\n```\n\n</details>")],
    DIVIDER,

    # ---- Section C: Math & Statistics ----
    section("C", "Math, Aggregations & Statistics",
        "Covers: ufuncs, aggregations, axis, percentiles, correlation."),

    code("import numpy as np\nrng = np.random.default_rng(7)\ndata = rng.normal(50, 10, (100, 4))  # 100 samples, 4 features\n"),

    md("### 🟢 C1 — Column statistics\nCompute the mean, std, min, and max for each column of `data`."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nprint('mean:', data.mean(axis=0).round(2))\nprint('std :', data.std(axis=0).round(2))\nprint('min :', data.min(axis=0).round(2))\nprint('max :', data.max(axis=0).round(2))\n```\n\n</details>")],

    md("### 🟢 C2 — Normalise\nZ-score normalise `data` column-wise (subtract mean, divide by std)."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nnorm = (data - data.mean(axis=0)) / data.std(axis=0)\nprint(norm.mean(axis=0).round(3))  # ≈ 0\nprint(norm.std(axis=0).round(3))   # ≈ 1\n```\n\n</details>")],

    md("### 🟡 C3 — Pearson correlation matrix\nCompute the 4×4 Pearson correlation matrix of `data`."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nprint(np.corrcoef(data.T).round(3))\n```\n\n</details>")],

    md("### 🟡 C4 — Percentile range\nCompute the inter-quartile range (IQR = Q75 − Q25) for each column."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\niq = np.percentile(data, 75, axis=0) - np.percentile(data, 25, axis=0)\nprint(iq.round(2))\n```\n\n</details>")],

    md("### 🔴 C5 — Outlier removal\nFor each column, remove rows where any value is > 3 standard deviations from the mean."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nmu = data.mean(axis=0); sigma = data.std(axis=0)\nmask = ((np.abs(data - mu)/sigma) < 3).all(axis=1)\nclean = data[mask]\nprint(f'Kept {clean.shape[0]}/100 rows')\n```\n\n</details>")],

    md("### 🔴 C6 — Running z-score\nUse `sliding_window_view` to compute a rolling z-score with window=20 on column 0 of `data`."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nfrom numpy.lib.stride_tricks import sliding_window_view\ncol = data[:,0]\nwins = sliding_window_view(col, 20)\nrolling_z = (col[19:] - wins.mean(axis=1)) / wins.std(axis=1)\nprint(rolling_z[:5].round(3))\n```\n\n</details>")],
    DIVIDER,

    # ---- Section D: Linear Algebra ----
    section("D", "Linear Algebra",
        "Covers: matmul, solve, eig, svd, norm, lstsq."),

    code("import numpy as np\nrng = np.random.default_rng(13)\nA = rng.random((4,4))\nb = rng.random(4)\n"),

    md("### 🟢 D1 — Matrix norm\nCompute the Frobenius norm of `A`."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nprint(np.linalg.norm(A,'fro').round(4))\n```\n\n</details>")],

    md("### 🟡 D2 — Solve Ax=b\nSolve the linear system `Ax = b` and verify `A @ x ≈ b`."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nx = np.linalg.solve(A, b)\nprint(np.allclose(A @ x, b))\n```\n\n</details>")],

    md("### 🟡 D3 — Eigenvalues\nCompute and print the eigenvalues of `A`."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nvals, _ = np.linalg.eig(A)\nprint(vals)\n```\n\n</details>")],

    md("### 🔴 D4 — Manual PCA\nFor a 50×3 random matrix:\n1. Centre the data\n2. Compute SVD\n3. Project onto the top-2 principal components"),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nX = rng.normal(0,1,(50,3))\nXc = X - X.mean(axis=0)\nU,S,Vt = np.linalg.svd(Xc, full_matrices=False)\nproj = Xc @ Vt[:2].T\nprint('projected shape:', proj.shape)\nprint('variance explained:', (S**2/sum(S**2)).round(3))\n```\n\n</details>")],

    md("### 🔴 D5 — Least-squares fit\nFit `y = ax² + bx + c` to 50 noisy data points using `np.linalg.lstsq`."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nx = np.linspace(-3, 3, 50)\ny = 2*x**2 - 3*x + 1 + rng.normal(0,0.5,50)\nA_ls = np.column_stack([x**2, x, np.ones(50)])\ncoeffs, *_ = np.linalg.lstsq(A_ls, y, rcond=None)\nprint('a,b,c:', coeffs.round(2))  # ≈ [2,-3,1]\n```\n\n</details>")],
    DIVIDER,

    # ---- Section E: Random & Simulation ----
    section("E", "Random Numbers & Simulation",
        "Covers: default_rng, distributions, Monte Carlo, bootstrap."),

    code("import numpy as np\nrng = np.random.default_rng(99)\n"),

    md("### 🟢 E1 — Dice roll\nSimulate 10 000 rolls of a fair 6-sided die. Print the frequency of each face."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nrolls = rng.integers(1, 7, 10000)\nvals, cnts = np.unique(rolls, return_counts=True)\nprint(dict(zip(vals, cnts)))\n```\n\n</details>")],

    md("### 🟡 E2 — Birthday problem\nEstimate by simulation: probability that ≥2 people in a group of 23 share a birthday."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nn_sim = 100000; n_people = 23\nhits = 0\nfor _ in range(n_sim):\n    bdays = rng.integers(1, 366, n_people)\n    if len(np.unique(bdays)) < n_people:\n        hits += 1\nprint(f'P(shared birthday) ≈ {hits/n_sim:.3f}')  # ≈ 0.507\n```\n\n</details>")],

    md("### 🟡 E3 — Bootstrap CI\nCompute a 95% bootstrap confidence interval for the median of 100 normal samples."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nsample = rng.normal(100, 15, 100)\nboot = np.array([np.median(rng.choice(sample, 100, replace=True)) for _ in range(10000)])\nprint(np.percentile(boot,[2.5,97.5]).round(2))\n```\n\n</details>")],

    md("### 🔴 E4 — Monte Carlo π (vectorised)\nEstimate π using 10 000 000 samples — NO Python loops."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nn=10_000_000; x=rng.uniform(-1,1,n); y=rng.uniform(-1,1,n)\nprint(f'π ≈ {4*(x**2+y**2<=1).mean():.5f}')\n```\n\n</details>")],

    md("### 🔴 E5 — Stock simulation (GBM)\nSimulate 252 daily returns for a stock using Geometric Brownian Motion:\n`S_t = S_0 * exp((μ - σ²/2)*t + σ*W_t)` where μ=0.1, σ=0.2, S_0=100."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nS0=100; mu=0.1; sigma=0.2; T=252\ndt = 1/T\nW = rng.normal(0, np.sqrt(dt), T)\nreturns = np.cumsum((mu - 0.5*sigma**2)*dt + sigma*W)\nS = S0 * np.exp(returns)\nprint(f'Final price: {S[-1]:.2f}  (started at {S0})')\n```\n\n</details>")],
    DIVIDER,

    # ---- Section F: Real-world Problems ----
    section("F", "Mini Projects — Real-world Problems",
        "Multi-step problems that combine multiple techniques."),

    md("### 🟡 F1 — Image filter\nCreate a 200×200 grayscale image (random uint8). Apply a 5×5 box blur using `convolve2d`-style (use `sliding_window_view` on rows then columns)."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nfrom numpy.lib.stride_tricks import sliding_window_view\nimport numpy as np\nrng = np.random.default_rng(5)\nimg = rng.integers(0,256,(200,200),dtype=np.uint8).astype(float)\n# 1-D horizontal blur\nh = sliding_window_view(img, 5, axis=1)\nblur_h = h.mean(axis=2)  # (200, 196)\n# 1-D vertical blur\nv = sliding_window_view(blur_h, 5, axis=0)\nblurred = v.mean(axis=2)  # (196, 196)\nprint('blurred shape:', blurred.shape)\n```\n\n</details>")],

    md("### 🟡 F2 — Polynomial regression\nGenerate 100 noisy points from `y = x³ - 2x + 1`. Fit a cubic polynomial using `np.polyfit` and compute RMSE."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nrng = np.random.default_rng(3)\nx = np.linspace(-3,3,100)\ny = x**3 - 2*x + 1 + rng.normal(0,1,100)\ncoeffs = np.polyfit(x, y, deg=3)\ny_pred = np.polyval(coeffs, x)\nrmse = np.sqrt(((y-y_pred)**2).mean())\nprint('coefficients:', coeffs.round(2))\nprint(f'RMSE: {rmse:.4f}')\n```\n\n</details>")],

    md("### 🔴 F3 — Mandelbrot set\nCompute the Mandelbrot set for a 400×400 grid. For each point c = x+iy, iterate `z = z² + c` up to 50 times. Record the escape iteration (how many steps before |z|>2)."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nimport numpy as np\nn = 400; max_iter = 50\nx = np.linspace(-2.5, 1.0, n)\ny = np.linspace(-1.25, 1.25, n)\nC = x[np.newaxis,:] + 1j*y[:,np.newaxis]  # (400,400) complex\nZ = np.zeros_like(C)\nM = np.zeros(C.shape, dtype=int)\nfor i in range(max_iter):\n    mask = np.abs(Z) <= 2\n    Z[mask] = Z[mask]**2 + C[mask]\n    M[mask] += 1\nprint('shape:', M.shape, 'min/max:', M.min(), M.max())\n```\n\n</details>")],

    md("### 🔴 F4 — PageRank\nImplement 1 iteration of the power method for PageRank on a 5×5 random web-link matrix."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nrng = np.random.default_rng(10)\nA = rng.random((5,5))\nA = A / A.sum(axis=0)  # column-stochastic\nd = 0.85\nn = 5\nP = d*A + (1-d)*np.ones((n,n))/n\nrank = np.ones(n)/n\nfor _ in range(100):\n    rank = P @ rank\nprint('PageRank:', rank.round(4))\nprint('sum:', rank.sum().round(4))  # should be 1.0\n```\n\n</details>")],
    DIVIDER,

    # ---- Section G: Tips & Debugging ----
    section("G", "Debugging & Common Pitfalls Quiz",
        "Identify and fix the bug in each snippet."),

    md("### 🟢 G1 — Bug: in-place sort\n```python\narr = np.array([3,1,4,1,5])\nsorted_arr = arr.sort()   # BUG!\nprint(sorted_arr[0])\n```\nWhat is the bug? How to fix it?"),
    *[md("<details><summary>▶ Solution</summary>\n\n`arr.sort()` returns `None`. Fix: `sorted_arr = np.sort(arr)` (returns a copy).\n\n</details>")],

    md("### 🟢 G2 — Bug: NaN comparison\n```python\nif data[i] == np.nan:   # BUG!\n    data[i] = 0\n```\nWhat is the bug? How to fix it?"),
    *[md("<details><summary>▶ Solution</summary>\n\n`np.nan == np.nan` is always `False`. Fix: `np.isnan(data[i])`.\n\n</details>")],

    md("### 🟡 G3 — Bug: dtype overflow\n```python\narr = np.array([200, 100], dtype=np.uint8)\nprint(arr[0] + arr[1])   # What is printed? Is it correct?\n```"),
    *[md("<details><summary>▶ Solution</summary>\n\n`uint8` max is 255. `200+100=300`, which wraps to `44`. Fix: cast first `arr.astype(np.int16)`.\n\n</details>")],

    md("### 🟡 G4 — Bug: axis confusion\n```python\nmat = np.arange(12).reshape(3,4)\nprint(mat.sum(axis=0))  # Bug: user wanted row sums\n```"),
    *[md("<details><summary>▶ Solution</summary>\n\n`axis=0` sums down rows → column sums. For row sums use `axis=1`.\n\n</details>")],

    md("### 🔴 G5 — Bug: broadcasting fails\n```python\na = np.ones((3,4))\nb = np.ones((4,3))\nprint(a + b)   # BUG: ValueError\n```\nFix without changing `a`."),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nprint(a + b.T)   # transpose b to (3,4)\n```\n\n</details>")],
    DIVIDER,

    section("H", "Final Challenge — Full Pipeline",
        "A complete end-to-end NumPy data science mini-project."),

    md("### 🔴 H1 — Complete ML Pipeline\n"
       "**Task**: Using only NumPy:\n"
       "1. Generate 500 samples with 3 features (normal dist, different μ and σ)\n"
       "2. Create a binary label `y = 1` if `0.5*f1 + 0.3*f2 - 0.2*f3 > 0` else 0\n"
       "3. Standardise the features\n"
       "4. Compute the 3×3 correlation matrix of features\n"
       "5. Report class balance (how many 0s and 1s)\n"
       "6. Compute mean feature values per class"),
    *[md("<details><summary>▶ Solution</summary>\n\n```python\nrng = np.random.default_rng(42)\nf1 = rng.normal(2,1,500)\nf2 = rng.normal(0,2,500)\nf3 = rng.normal(-1,1.5,500)\nX = np.column_stack([f1,f2,f3])\ny = (0.5*f1 + 0.3*f2 - 0.2*f3 > 0).astype(int)\n\n# Standardise\nX_std = (X - X.mean(axis=0)) / X.std(axis=0)\n\n# Correlation\nprint('Correlation matrix:')\nprint(np.corrcoef(X_std.T).round(3))\n\n# Class balance\nprint(f'Class 0: {(y==0).sum()}  Class 1: {(y==1).sum()}')\n\n# Mean per class\nfor c in [0,1]:\n    print(f'Class {c} means: {X_std[y==c].mean(axis=0).round(3)}')\n```\n\n</details>")],

    DIVIDER,
    md("---\n"
       "## Congratulations! 🎉\n"
       "You've completed the full NumPy learning series.\n\n"
       "**What you've mastered:**\n"
       "- Array creation, indexing, slicing, and manipulation\n"
       "- Ufuncs, broadcasting, and vectorised operations\n"
       "- Linear algebra, random numbers, sorting\n"
       "- File I/O, structured arrays, memory mapping\n"
       "- Performance, signal processing, and real-world pipelines\n\n"
       "**Next steps:**\n"
       "- Pandas — `pd.DataFrame` built on NumPy for labelled data\n"
       "- Matplotlib / Seaborn — visualise your arrays\n"
       "- scikit-learn — machine learning with NumPy arrays\n"
       "- SciPy — scientific computing (signal, image, stats, optimisation)\n"),
])

print("\nNumPy Part 4 (lesson 20 Mega Practice) built in", ROOT.resolve())
