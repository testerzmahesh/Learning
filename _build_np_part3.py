"""NumPy notebooks Part 3 — lessons 15-20 (advanced + mega practice)."""
from _np_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, ROOT,
)

# =============================================================================
# 15 — Performance & Vectorisation
# =============================================================================
build_notebook("15_Performance_Vectorisation.ipynb", [
    banner("15", "Performance and Vectorisation",
           "Write NumPy that is 100× faster — by thinking in arrays, not loops.",
           learn=[
               "The vectorisation mindset — replace loops with array ops",
               "Memory layout: C-order vs F-order",
               "`np.einsum` — the ultimate tensor contraction",
               "Profiling: `%timeit` and `perf_counter`",
               "When to use Numba / Cython",
           ],
           prereq=["ufuncs", "broadcasting"]),
    DIVIDER,

    section(1, "Vectorise everything",
        "Every Python loop over array elements can (usually) be replaced with a NumPy op."),
    *example('import numpy as np, time\n\nn = 1_000_000\narr = np.random.default_rng(42).random(n)\n\n# Python loop — slow\nt0 = time.perf_counter()\nresult = [x**2 for x in arr]\nprint(f"Python loop:  {time.perf_counter()-t0:.4f}s")\n\n# NumPy vectorised — fast\nt0 = time.perf_counter()\nresult = arr**2\nprint(f"NumPy arr**2: {time.perf_counter()-t0:.4f}s")'),
    DIVIDER,

    section(2, "Memory layout — C vs Fortran order",
        "Row-major (C) order: rows are contiguous. Column-major (F) order: columns are contiguous."),
    *example('mat = np.arange(12).reshape(3,4)\nprint("C-order (default):", mat.flags["C_CONTIGUOUS"])\nprint("F-order:", mat.flags["F_CONTIGUOUS"])\n\nmat_f = np.asfortranarray(mat)\nprint("F-order copy:", mat_f.flags["F_CONTIGUOUS"])\n\n# Access pattern matters — row access is fast for C-order\nt0 = time.perf_counter()\nfor i in range(1000):\n    _ = mat[0, :]\nprint(f"row slice: {time.perf_counter()-t0:.6f}s")\n\nt0 = time.perf_counter()\nfor i in range(1000):\n    _ = mat_f[:, 0]\nprint(f"col slice F: {time.perf_counter()-t0:.6f}s")'),
    DIVIDER,

    section(3, "np.einsum — Einstein summation notation",
        "Expresses any combination of dot products, outer products, and traces concisely."),
    *example('import numpy as np\n\na = np.array([1,2,3,4])\nb = np.array([5,6,7,8])\nA = np.arange(1,10).reshape(3,3).astype(float)\nB = A.T\n\n# Dot product\nprint(np.einsum("i,i->", a, b))           # 70\n\n# Outer product\nprint(np.einsum("i,j->ij", a[:3], b[:3]))\n\n# Matrix multiply\nprint(np.einsum("ij,jk->ik", A, B))\n\n# Trace (sum of diagonal)\nprint(np.einsum("ii->", A))\n\n# Element-wise then sum (like frobenius)\nprint(np.einsum("ij,ij->", A, B))'),
    DIVIDER,

    section(4, "Stride tricks — views without copies",
        "Manipulate strides to create sliding windows and other views."),
    *example('from numpy.lib.stride_tricks import sliding_window_view\n\narr = np.arange(10)\nwindows = sliding_window_view(arr, window_shape=3)\nprint(windows)        # each row is a window of 3 consecutive elements\nprint(windows.mean(axis=1))   # rolling mean of window 3'),
    DIVIDER,

    section(5, "When NumPy isn't enough",
        "Vectorised NumPy is still Python → C. For custom loops, use Numba."),
    *example('# Numba example (requires: pip install numba)\ntry:\n    from numba import njit\n\n    @njit\n    def fast_sum(arr):\n        total = 0.0\n        for x in arr:\n            total += x\n        return total\n\n    a = np.random.random(1_000_000)\n    t0 = time.perf_counter()\n    _ = fast_sum(a)  # first call JIT compiles\n    fast_sum(a)      # second call is compiled\n    t0 = time.perf_counter()\n    fast_sum(a)\n    print(f"Numba JIT: {time.perf_counter()-t0:.6f}s")\n    t0 = time.perf_counter()\n    _ = a.sum()\n    print(f"np.sum  : {time.perf_counter()-t0:.6f}s")\nexcept ImportError:\n    print("numba not installed — pip install numba")'),

    tricks([
        "`np.einsum('ij,ij->i', A, B)` — element-wise multiply then sum across each row.",
        "`np.einsum` with `optimize=True` automatically picks the best contraction order.",
        "Use `order='F'` in array operations if your algorithm accesses columns frequently.",
        "`arr.copy(order='C')` forces C-contiguous layout — useful before passing to C extensions.",
        "`np.may_share_memory(a, b)` checks if two arrays might share memory.",
    ]),

    facts([
        "NumPy operations on C-contiguous arrays are faster because CPU cache lines match row access.",
        "`np.einsum` was inspired by Einstein summation notation from tensor calculus.",
        "Numba JIT-compiles Python+NumPy to LLVM IR — sometimes matching hand-written C performance.",
        "`sliding_window_view` was added in NumPy 1.20 (2021) — before that you needed `stride_tricks.as_strided`.",
    ]),

    pitfalls([
        "Creating many small arrays in a loop is slow due to allocation — pre-allocate with `np.empty`.",
        "F-order arrays are slower for row-wise access — always know your access pattern.",
        "`np.einsum` can be slow without `optimize=True` for complex contractions.",
        "`as_strided` (legacy stride tricks) is dangerous — wrong strides cause memory corruption.",
    ]),

    *practice(
        warmup=[
            "Time a Python loop squaring 500 000 elements vs `arr**2`.",
            "Create a C-order and F-order copy of the same matrix and verify flags.",
            "Use `np.einsum` to compute the dot product of two vectors.",
        ],
        core=[
            "Use `np.einsum` to compute matrix multiplication of two 4×4 matrices.",
            "Use `np.einsum` to compute the trace of a matrix.",
            "Use `sliding_window_view` for a rolling mean with window=5 on 100 values.",
            "Pre-allocate an output array and use `out=` parameter to write in-place.",
        ],
        challenge=[
            "Implement a batched matrix multiply for a `(32, 4, 4)` array using `np.einsum`.",
            "Benchmark: loop vs `np.einsum` vs `@` for 100 matrix multiplications.",
            "Use `sliding_window_view` to compute a rolling standard deviation.",
        ],
    ),
    solutions("""import numpy as np, time
from numpy.lib.stride_tricks import sliding_window_view

n = 500_000
arr = np.random.default_rng(1).random(n)
t0=time.perf_counter(); _ = [x**2 for x in arr]; print("loop:", time.perf_counter()-t0)
t0=time.perf_counter(); _ = arr**2; print("vec:", time.perf_counter()-t0)

mat = np.arange(12).reshape(3,4)
mat_f = np.asfortranarray(mat)
print(mat.flags["C_CONTIGUOUS"], mat_f.flags["F_CONTIGUOUS"])

a = np.array([1,2,3]); b = np.array([4,5,6])
print(np.einsum("i,i->", a, b))

A = np.arange(1,17).reshape(4,4).astype(float)
B = A.T
print(np.einsum("ij,jk->ik", A, B))
print(np.einsum("ii->", A))   # trace

ts = np.random.default_rng(2).normal(0,1,100)
wins = sliding_window_view(ts, 5)
print(wins.mean(axis=1)[:5])
print(wins.std(axis=1)[:5])

# Batched matmul
batch = np.random.default_rng(3).random((32,4,4))
result = np.einsum("bij,bjk->bik", batch, batch)
print(result.shape)
"""),

    quiz([
        ("Why is vectorised NumPy faster than Python loops?", "C/SIMD execution — no Python object overhead per element."),
        ("What does `np.einsum('ij,jk->ik', A, B)` compute?", "Matrix multiplication A @ B."),
        ("When to use Numba?", "When you need a custom loop that can't be expressed as NumPy ops."),
        ("What is `sliding_window_view` used for?", "Creating rolling window views for rolling statistics without copying data."),
    ]),

    recap([
        "Vectorise every loop — NumPy's C backend is 10–100× faster.",
        "`np.einsum` expresses any tensor operation concisely.",
        "`sliding_window_view` for rolling windows — zero copy.",
        "Numba for custom C-speed loops that can't be vectorised.",
    ]),

    next_lesson("16", "NumPy and pandas Integration"),
])


# =============================================================================
# 16 — NumPy + pandas Integration
# =============================================================================
build_notebook("16_NumPy_Pandas.ipynb", [
    banner("16", "NumPy and pandas Integration",
           "Two sides of the same coin — know when to use which.",
           learn=[
               "Convert between DataFrame/Series and ndarray",
               "Pass NumPy arrays to pandas and vice versa",
               "When pandas calls NumPy under the hood",
               "Apply NumPy ufuncs directly on pandas objects",
           ],
           prereq=["NumPy basics", "pandas basics"]),
    DIVIDER,

    section(1, "DataFrame ↔ ndarray",
        "`df.to_numpy()` and `np.array(df)` extract the underlying array."),
    *example('import numpy as np\nimport pandas as pd\n\ndf = pd.DataFrame({"a":[1,2,3],"b":[4.0,5.0,6.0],"c":[7,8,9]})\n\n# Extract as NumPy array\narr = df.to_numpy()\nprint(arr, arr.dtype)\n\n# Back to DataFrame\ndf2 = pd.DataFrame(arr, columns=["a","b","c"])\nprint(df2)\n\n# Series → 1-D array\ns = pd.Series([10, 20, 30])\nprint(s.to_numpy())\nprint(np.array(s))'),
    DIVIDER,

    section(2, "Apply NumPy ufuncs to pandas objects",
        "Most ufuncs work directly on Series and DataFrames."),
    *example('df = pd.DataFrame({"x": [1.0, 4.0, 9.0, 16.0], "y": [0.0, np.pi/6, np.pi/4, np.pi/2]})\n\ndf["sqrt_x"] = np.sqrt(df["x"])\ndf["sin_y"]  = np.sin(df["y"])\nprint(df.round(4))'),
    DIVIDER,

    section(3, "Pandas uses NumPy internally",
        "Understanding the boundary helps you choose the right tool."),
    *example('df = pd.DataFrame({"a":[1,2,3],"b":[4,5,6]})\n\n# Under the hood\nprint(df["a"].values)          # returns a NumPy array (or ExtensionArray)\nprint(type(df["a"].values))\n\n# NumPy operations via DataFrame\nprint(df.values.sum(axis=0))   # same as df.sum()'),
    DIVIDER,

    section(4, "When to use NumPy vs pandas",
        "| Task | Use |\n"
        "|------|-----|\n"
        "| Pure numerical computation | NumPy |\n"
        "| Tabular data with labels | pandas |\n"
        "| Linear algebra | NumPy (`np.linalg`) |\n"
        "| Groupby / merge / resample | pandas |\n"
        "| Image / signal / FFT | NumPy |\n"
        "| CSV / Excel / SQL | pandas |\n"
        "| ML feature matrix | NumPy (`to_numpy()` to convert) |"),
    *example('# scikit-learn expects NumPy arrays\nfrom sklearn.preprocessing import StandardScaler\n\ndf = pd.DataFrame({"height":[170,180,160,175],"weight":[70,80,60,75]})\n\nX = df.to_numpy()\nscaler = StandardScaler()\nX_scaled = scaler.fit_transform(X)\n\n# Back to DataFrame for inspection\nprint(pd.DataFrame(X_scaled, columns=df.columns).round(3))'),

    tricks([
        "`df.to_numpy()` is the modern way — old code uses `df.values` (still works).",
        "`pd.Series(arr, index=idx)` wraps a NumPy array in a Series — zero copy if dtypes match.",
        "Apply ufuncs element-wise: `np.log(df['col'])` returns a pandas Series.",
        "`df.select_dtypes('number').to_numpy()` for the feature matrix in ML pipelines.",
    ]),

    facts([
        "pandas was built on top of NumPy — until pandas 2.0 which added optional Arrow backend.",
        "pandas `Series.values` returns a NumPy array for numeric dtypes and an `ExtensionArray` for others.",
        "scikit-learn, statsmodels, and most ML libraries accept both NumPy arrays and DataFrames.",
    ]),

    pitfalls([
        "`df.values` with mixed dtypes (int + float + object) upcasts everything to `object` — use `select_dtypes` first.",
        "Modifying `df.to_numpy()` does NOT modify the DataFrame — it's always a copy.",
        "Passing a DataFrame to a NumPy function that expects 1-D silently reduces dimensions.",
    ]),

    *practice(
        warmup=[
            "Convert a 3-column DataFrame to a NumPy array. Check shape and dtype.",
            "Wrap a NumPy array in a pandas DataFrame with custom column names.",
            "Apply `np.sqrt` directly to a pandas Series.",
        ],
        core=[
            "Extract a feature matrix from a DataFrame and standardise it with NumPy.",
            "Use `np.linalg.norm` on each row of a DataFrame (convert first).",
            "Apply `np.log1p` to a pandas column (log(1+x) for non-negative data).",
            "Reconstruct a DataFrame from a normalised NumPy array.",
        ],
        challenge=[
            "Implement a manual `StandardScaler` using only NumPy; apply to a pandas DataFrame.",
            "Compute pairwise Euclidean distances between all rows of a pandas DataFrame using NumPy broadcasting.",
            "Build a small ML pipeline: DataFrame → select numeric → to_numpy() → normalise → train.",
        ],
    ),
    solutions("""import numpy as np, pandas as pd

df = pd.DataFrame({"a":[1,2,3],"b":[4.0,5.0,6.0]})
arr = df.to_numpy()
print(arr.shape, arr.dtype)

back = pd.DataFrame(arr, columns=["a","b"])
print(back)

s = pd.Series([1.0, 4.0, 9.0, 16.0])
print(np.sqrt(s))

# Standardise
data = pd.DataFrame({"h":[170,180,160,175],"w":[70,80,60,75]})
X = data.to_numpy().astype(float)
X_std = (X - X.mean(axis=0)) / X.std(axis=0)
print(pd.DataFrame(X_std, columns=data.columns).round(3))

# Row norms
norms = np.linalg.norm(X, axis=1)
print(norms)

# log1p
df2 = pd.DataFrame({"sales":[0,100,500,1000]})
df2["log_sales"] = np.log1p(df2["sales"])
print(df2)

# Pairwise distances
M = df2[["sales"]].to_numpy().astype(float)
diffs = M[:, np.newaxis] - M[np.newaxis, :]
dist = np.sqrt((diffs**2).sum(axis=2))
print(pd.DataFrame(dist))
"""),

    quiz([
        ("How to get a NumPy array from a DataFrame?", "`df.to_numpy()` — always a copy."),
        ("Does NumPy ufunc work on pandas Series?", "Yes — returns a pandas Series with the same index."),
        ("Why `select_dtypes` before `to_numpy`?", "Mixed dtypes upcast to `object` dtype — slow and wrong for ML."),
        ("Does modifying `df.to_numpy()` change the DataFrame?", "No — `to_numpy()` always returns a copy."),
    ]),

    recap([
        "`df.to_numpy()` — DataFrame to array; `pd.DataFrame(arr)` — back.",
        "NumPy ufuncs work directly on pandas objects.",
        "Use NumPy for math; pandas for labelled tabular analysis.",
        "ML pipeline: DataFrame → `select_dtypes` → `to_numpy()` → model.",
    ]),

    next_lesson("17", "Image and Signal Processing Basics"),
])


# =============================================================================
# 17 — Image & Signal Processing Basics
# =============================================================================
build_notebook("17_Image_Signal_Processing.ipynb", [
    banner("17", "Image and Signal Processing Basics",
           "Arrays ARE images and signals — see how NumPy makes them easy.",
           learn=[
               "Images as uint8 arrays — shape (H, W, 3)",
               "Basic image operations: crop, flip, rotate, adjust brightness",
               "1-D signals and convolution",
               "FFT — frequency analysis with `np.fft`",
           ],
           prereq=["array manipulation", "ufuncs"]),
    DIVIDER,

    section(1, "Images are just arrays",
        "An RGB image is a 3-D array of shape `(height, width, 3)` with `uint8` values (0–255)."),
    *example('import numpy as np\nimport matplotlib; matplotlib.use("Agg")\nimport matplotlib.pyplot as plt\n\n# Create a synthetic 100×100 RGB image\nrng = np.random.default_rng(42)\nimg = rng.integers(0, 256, (100, 100, 3), dtype=np.uint8)\nprint("shape:", img.shape)   # (H, W, channels)\nprint("dtype:", img.dtype)\nprint("min/max:", img.min(), img.max())'),
    DIVIDER,

    section(2, "Basic image operations",
        "All just array operations — no special library needed."),
    *example('# Crop: slice rows and columns\ncrop = img[20:70, 30:80, :]   # 50×50 centre region\nprint("crop shape:", crop.shape)\n\n# Flip horizontal\nflipped_h = img[:, ::-1, :]\n\n# Flip vertical\nflipped_v = img[::-1, :, :]\n\n# Convert to grayscale (luminance formula)\ngray = (0.299*img[:,:,0] + 0.587*img[:,:,1] + 0.114*img[:,:,2]).astype(np.uint8)\nprint("gray shape:", gray.shape)\n\n# Brightness +50, clip to [0,255]\nbright = np.clip(img.astype(np.int16) + 50, 0, 255).astype(np.uint8)'),
    DIVIDER,

    section(3, "1-D signals and convolution",
        "Signals are 1-D arrays — convolution with a kernel = filtering."),
    *example('# Simulate a noisy signal\nt = np.linspace(0, 2*np.pi, 200)\nsignal = np.sin(t) + np.random.default_rng(1).normal(0, 0.3, 200)\n\n# Smooth with a box filter (moving average)\nkernel = np.ones(11) / 11\nsmoothed = np.convolve(signal, kernel, mode="same")\n\nprint("signal[:5] :", signal[:5].round(3))\nprint("smoothed[:5]:", smoothed[:5].round(3))'),
    DIVIDER,

    section(4, "FFT — frequency analysis",
        "`np.fft.fft` decomposes a signal into its frequency components."),
    *example('# Synthesise a signal: 5 Hz + 15 Hz sine waves\nfs = 500        # sampling frequency (Hz)\nt = np.linspace(0, 1, fs, endpoint=False)\nsignal = np.sin(2*np.pi*5*t) + 0.5*np.sin(2*np.pi*15*t)\n\n# FFT\nfft_vals = np.fft.fft(signal)\nfreqs    = np.fft.fftfreq(len(signal), d=1/fs)\n\n# Magnitude spectrum (only positive frequencies)\npos_mask = freqs > 0\nmagnitude = np.abs(fft_vals[pos_mask]) / len(signal) * 2\nfreqs_pos = freqs[pos_mask]\n\n# Top 3 frequency components\ntop3_idx = np.argsort(magnitude)[::-1][:3]\nprint("Top frequencies (Hz):", freqs_pos[top3_idx].round(1))\nprint("Magnitudes          :", magnitude[top3_idx].round(3))'),
    DIVIDER,

    section(5, "Save and display",
        "Use matplotlib to visualise arrays as images."),
    *example('# Create a gradient image\nH, W = 200, 200\ny, x = np.mgrid[0:H, 0:W]\nrgb = np.stack([\n    (x / W * 255).astype(np.uint8),    # red channel\n    (y / H * 255).astype(np.uint8),    # green channel\n    np.zeros((H,W), dtype=np.uint8),   # blue channel\n], axis=2)\n\nplt.figure(figsize=(3,3))\nplt.imshow(rgb)\nplt.axis("off")\nplt.title("Gradient image")\nplt.savefig("gradient.png", dpi=72, bbox_inches="tight")\nplt.close()\nprint("saved gradient.png")'),

    tricks([
        "`img.mean(axis=2)` averages channels — a simple grayscale conversion.",
        "`np.clip(img.astype(int) + delta, 0, 255).astype(np.uint8)` — safe brightness adjust.",
        "`np.fft.rfft` for real signals — twice as fast as `fft`, returns only positive frequencies.",
        "`np.convolve(s, kernel, mode='same')` keeps the output the same length as the input.",
        "`np.mgrid[0:H, 0:W]` generates coordinate grids — like `meshgrid` but for integer ranges.",
    ]),

    facts([
        "Images in PIL, OpenCV, and matplotlib are stored as NumPy `uint8` arrays internally.",
        "FFT (Fast Fourier Transform) runs in O(n log n) — NumPy uses the FFTPACK library.",
        "The Nyquist theorem: you need a sampling rate ≥ 2× the highest frequency to reconstruct a signal.",
        "NumPy's `fft` returns complex numbers — magnitude = `|fft|`, phase = `angle(fft)`.",
    ]),

    pitfalls([
        "Always `clip` after arithmetic on `uint8` images — overflow wraps silently.",
        "`np.fft.fft` output is symmetric for real inputs — use `rfft` for half the computation.",
        "Grayscale conversion is NOT just averaging channels — use the luminance formula.",
        "FFT magnitude needs to be normalised by `N` or `N/2` depending on convention.",
    ]),

    *practice(
        warmup=[
            "Create a 100×100 random RGB image. Print shape, dtype, min, max.",
            "Crop the centre 50×50 region.",
            "Convert to grayscale using the luminance formula.",
        ],
        core=[
            "Adjust brightness by +30, ensuring no overflow (clip to 0–255).",
            "Generate a noisy sine wave; smooth with a 7-point moving average using `convolve`.",
            "Synthesise a 10 Hz + 25 Hz signal, compute FFT, identify the top 2 frequency components.",
            "Create a horizontal gradient image and save it as PNG.",
        ],
        challenge=[
            "Implement a 2-D box blur by applying 1-D convolution along rows then columns.",
            "Compute the power spectral density (PSD = |FFT|²/N) and find the dominant frequency.",
            "Generate a rotating gradient image (H×W×3) where hue varies with angle from centre.",
        ],
    ),
    solutions("""import numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)
img = rng.integers(0, 256, (100,100,3), dtype=np.uint8)
print(img.shape, img.dtype, img.min(), img.max())

crop = img[25:75, 25:75, :]
print(crop.shape)

gray = (0.299*img[:,:,0] + 0.587*img[:,:,1] + 0.114*img[:,:,2]).astype(np.uint8)
print(gray.shape)

bright = np.clip(img.astype(np.int16)+30, 0, 255).astype(np.uint8)

t = np.linspace(0, 2*np.pi, 200)
sig = np.sin(t) + rng.normal(0, 0.3, 200)
kernel = np.ones(7)/7
smooth = np.convolve(sig, kernel, mode='same')

fs = 500; t2 = np.linspace(0,1,fs,endpoint=False)
sig2 = np.sin(2*np.pi*10*t2) + 0.5*np.sin(2*np.pi*25*t2)
fft = np.fft.rfft(sig2)
freqs = np.fft.rfftfreq(fs, 1/fs)
mag = np.abs(fft) * 2/fs
top = np.argsort(mag)[::-1][:2]
print("top freqs:", freqs[top])

H,W=200,200; y,x=np.mgrid[0:H,0:W]
rgb=np.stack([(x/W*255).astype(np.uint8),(y/H*255).astype(np.uint8),np.zeros((H,W),dtype=np.uint8)],axis=2)
plt.imsave("grad.png",rgb); print("saved")

# PSD
psd = np.abs(np.fft.rfft(sig2))**2 / fs
freqs_r = np.fft.rfftfreq(fs, 1/fs)
print("dominant freq:", freqs_r[np.argmax(psd)], "Hz")
"""),

    quiz([
        ("Shape of an RGB image of H×W?", "`(H, W, 3)` — height, width, 3 colour channels."),
        ("Why clip before converting back to uint8?", "uint8 overflow wraps silently — clip to [0,255] first."),
        ("What is `np.fft.rfft` vs `fft`?", "`rfft` is for real inputs — returns only positive frequencies, twice as fast."),
        ("Grayscale from RGB?", "`0.299*R + 0.587*G + 0.114*B` — the ITU-R luminance formula."),
    ]),

    recap([
        "Images = `(H, W, 3) uint8` arrays — crop/flip/adjust are just array slicing.",
        "Signals = 1-D arrays — `np.convolve` for filtering.",
        "`np.fft.rfft` → frequency domain — find dominant frequencies.",
        "Always `clip` arithmetic results on `uint8` data to avoid overflow.",
    ]),

    next_lesson("18", "Best Practices"),
])


# =============================================================================
# 18 — Best Practices
# =============================================================================
build_notebook("18_Best_Practices.ipynb", [
    banner("18", "NumPy Best Practices",
           "Write NumPy code that is correct, fast, and maintainable.",
           learn=[
               "Shape consistency — always check shapes before operating",
               "Copy vs view — know which you have",
               "Numerical stability — overflow, underflow, and NaN",
               "API hygiene — seeds, dtypes, and avoid deprecated patterns",
           ],
           prereq=["all NumPy lessons"]),
    DIVIDER,

    section(1, "Always check shapes",
        "Shape mismatches are the #1 source of silent bugs in NumPy."),
    *example('import numpy as np\n\n# Good habit: print shape at every key step\ndef process(X, y):\n    assert X.ndim == 2, f"X must be 2-D, got {X.ndim}-D"\n    assert X.shape[0] == y.shape[0], f"Row count mismatch: {X.shape[0]} vs {y.shape[0]}"\n    return X, y\n\nX = np.random.default_rng(1).random((100, 5))\ny = np.random.default_rng(1).random(100)\nX, y = process(X, y)\nprint(f"X: {X.shape}  y: {y.shape}")'),
    DIVIDER,

    section(2, "Know your copies and views",
        "The golden rule: slices = views; fancy indexing = copies."),
    *example('arr = np.arange(10)\n\n# Views\nslice_v  = arr[2:5]      # view\ntranspose = arr.T         # view\nreshaped = arr.reshape(2,5)  # view (usually)\n\n# Copies\nfancy   = arr[[0,2,4]]   # copy\nbool_m  = arr[arr > 5]   # copy\nexplicit = arr.copy()    # explicit copy\n\n# Check ownership\nprint("slice is view?  ", slice_v.base is arr)\nprint("fancy is view?  ", fancy.base is None)'),
    DIVIDER,

    section(3, "Numerical stability",
        "Overflow, underflow, and NaN — detect and handle them."),
    *example('# Overflow check\na = np.array([1e300, 1e300], dtype=np.float64)\nprint(a * 10)    # inf — overflow\n\n# NaN propagation\nb = np.array([1.0, np.nan, 3.0])\nprint(b.sum())   # nan — propagates!\nprint(np.nansum(b))  # 4.0 — NaN-safe\n\n# Detect issues\nprint(np.any(np.isinf(a * 10)))\nprint(np.any(np.isnan(b)))\n\n# Numerically stable log-sum-exp\ndef logsumexp(x):\n    m = x.max()\n    return m + np.log(np.sum(np.exp(x - m)))\n\nx = np.array([1000.0, 1001.0, 1002.0])\nprint(logsumexp(x))   # works!  (naive exp(1000) = inf)'),
    DIVIDER,

    section(4, "API best practices",
        "Write NumPy code that is correct across versions and environments."),
    *example('# 1. Use default_rng, not np.random.seed\nrng = np.random.default_rng(42)   # GOOD\n# np.random.seed(42)              # AVOID\n\n# 2. Explicit dtypes\narr = np.array([1,2,3], dtype=np.int32)   # GOOD\n# arr = np.array([1,2,3])                 # type depends on platform\n\n# 3. Use np.testing for comparisons\na = np.array([1.0/3, 2.0/3])\nb = np.array([0.333333333, 0.666666666])\nnp.testing.assert_allclose(a, b, rtol=1e-6)\nprint("arrays are close!")\n\n# 4. Prefer axis-aware aggregation\nmat = np.arange(12).reshape(3,4)\nprint(mat.sum(axis=1, keepdims=True).shape)  # (3,1) not (3,)'),

    tricks([
        "`np.testing.assert_allclose(a, b, rtol=1e-6)` — the correct way to test float arrays.",
        "`np.isfinite(arr).all()` — verify no inf or NaN before feeding to an algorithm.",
        "`arr = np.asarray(x)` — accepts lists, tuples, arrays — safer than `np.array(x)`.",
        "`np.broadcast_shapes(a.shape, b.shape)` — pre-validate broadcasting before the op.",
        "Add `# shape: (n, 3)` comments to complex array variables — invaluable for debugging.",
    ]),

    facts([
        "`np.nan` is a float value — `int` arrays cannot hold NaN.",
        "`inf * 0 = nan` in IEEE 754 — NumPy follows the standard exactly.",
        "`np.testing` module has 10+ assertion functions — use them in your unit tests.",
        "NumPy's `__version__` attribute and deprecation warnings help track API changes across versions.",
    ]),

    pitfalls([
        "`arr == np.nan` is always `False` — use `np.isnan(arr)`.",
        "Comparing float arrays with `==` is almost always wrong — use `np.isclose` or `np.testing.assert_allclose`.",
        "Using `np.random.seed()` globally causes non-reproducible results in multi-threaded code.",
        "Silent integer overflow: `np.array([200], dtype=np.uint8) + 100 → 44`.",
    ]),

    *practice(
        warmup=[
            "Write an assertion that checks a 2-D feature array has exactly 4 columns.",
            "Determine if an array slice is a view or copy.",
            "Detect and count NaN and Inf values in an array.",
        ],
        core=[
            "Implement `logsumexp` numerically stably — verify on `[1000,1001,1002]`.",
            "Use `np.testing.assert_allclose` to verify two arrays are equal within 1e-7.",
            "Write a function `safe_divide(a, b)` that returns NaN where b==0.",
            "Show that `int8` overflow is silent and fix it by upcasting first.",
        ],
        challenge=[
            "Write a `validate_array(arr, shape=None, dtype=None, finite=True)` function that raises informative errors.",
            "Implement a numerically stable sigmoid using the `logsumexp` trick.",
            "Write unit tests for a `normalise(arr)` function covering: normal case, all-zeros, NaN input.",
        ],
    ),
    solutions("""import numpy as np

X = np.random.default_rng(1).random((50,4))
assert X.shape[1] == 4, f"Need 4 cols, got {X.shape[1]}"

arr = np.arange(10)
s = arr[2:5]
print("slice is view:", s.base is arr)
f = arr[[0,2,4]]
print("fancy is view:", f.base is None)

bad = np.array([1.0, np.nan, np.inf, -np.inf, 2.0])
print("NaN count:", np.isnan(bad).sum())
print("Inf count:", np.isinf(bad).sum())

def logsumexp(x):
    m = x.max()
    return m + np.log(np.sum(np.exp(x - m)))
print(logsumexp(np.array([1000.0,1001.0,1002.0])))

a = np.array([1.0/3]); b = np.array([0.33333333])
np.testing.assert_allclose(a, b, rtol=1e-6)

def safe_divide(a, b):
    return np.where(b == 0, np.nan, a/np.where(b==0, 1, b))
print(safe_divide(np.array([1,2,3]), np.array([1,0,3])))

# int8 overflow demo
a8 = np.array([120], dtype=np.int8)
print(a8 + 20)   # overflow: -116
print(a8.astype(np.int16) + 20)  # correct: 140

def validate_array(arr, shape=None, dtype=None, finite=True):
    if shape and arr.shape != shape:
        raise ValueError(f"Expected shape {shape}, got {arr.shape}")
    if dtype and arr.dtype != np.dtype(dtype):
        raise TypeError(f"Expected dtype {dtype}, got {arr.dtype}")
    if finite and not np.isfinite(arr).all():
        raise ValueError("Array contains inf or nan")
    return arr

print(validate_array(np.array([1.0,2.0,3.0]), finite=True))
"""),

    quiz([
        ("How to check float arrays for equality?", "`np.testing.assert_allclose(a, b, rtol=1e-6)` or `np.isclose(a, b)`."),
        ("Does a slice return a view?", "Yes — slicing returns a view; modifying it modifies the original."),
        ("How to detect NaN?", "`np.isnan(arr)` — never `arr == np.nan`."),
        ("Silent int overflow danger?", "`uint8 + large_value` wraps around silently — upcast first."),
    ]),

    recap([
        "Always assert shapes early — silent shape mismatches cause wrong results.",
        "Slice = view; fancy index = copy — `arr.base` tells you.",
        "Use `np.nansum`, `np.isnan`, `np.isfinite` for numerically robust code.",
        "`np.testing.assert_allclose` — the right way to compare float arrays in tests.",
    ]),

    next_lesson("19", "NumPy in Practice"),
])


# =============================================================================
# 19 — NumPy in Practice
# =============================================================================
build_notebook("19_NumPy_in_Practice.ipynb", [
    banner("19", "NumPy in Practice",
           "Real workflows — statistics, ML prep, simulations, and data pipelines.",
           learn=[
               "End-to-end data pipeline with NumPy",
               "Feature engineering with array operations",
               "Statistical analysis workflow",
               "Simulation: random walk, Monte Carlo",
           ],
           prereq=["all NumPy lessons"]),
    DIVIDER,

    section(1, "Data pipeline — load, clean, analyse",
        "A realistic end-to-end NumPy workflow."),
    *example('import numpy as np\n\n# Simulate raw sensor data\nrng = np.random.default_rng(42)\nn = 500\ntime_axis = np.arange(n)\ntemp = 20 + 5*np.sin(2*np.pi*time_axis/100) + rng.normal(0, 0.5, n)  # °C with noise\n\n# Inject some anomalies and missing values (-999)\ntemp[rng.integers(0, n, 15)] = -999\n\n# 1. Detect and remove missing\nvalid = temp != -999\nclean_temp = temp[valid]\nclean_time = time_axis[valid]\n\n# 2. Smooth with rolling mean\nkernel = np.ones(11) / 11\nfrom numpy.lib.stride_tricks import sliding_window_view\nwins = sliding_window_view(clean_temp, 11)\nsmoothed = wins.mean(axis=1)\n\n# 3. Summary stats\nprint(f"n={len(clean_temp)}  mean={clean_temp.mean():.2f}  std={clean_temp.std():.2f}")\nprint(f"min={clean_temp.min():.2f}  max={clean_temp.max():.2f}")\nprint(f"outliers (>3σ): {((clean_temp - clean_temp.mean())/clean_temp.std() > 3).sum()}")'),
    DIVIDER,

    section(2, "Feature engineering for ML",
        "Transform raw data into a feature matrix."),
    *example('# Raw features\nrng = np.random.default_rng(1)\nn = 200\nheight = rng.normal(170, 10, n)    # cm\nweight = rng.normal(70, 12, n)     # kg\nage    = rng.integers(20, 65, n)   # years\n\n# Feature matrix\nX = np.column_stack([height, weight, age]).astype(np.float64)\n\n# Derived features\nbmi = weight / (height/100)**2\nX_aug = np.column_stack([X, bmi])\n\n# Normalise (z-score)\nmu = X_aug.mean(axis=0)\nsigma = X_aug.std(axis=0)\nX_norm = (X_aug - mu) / sigma\n\nprint("Shape:", X_norm.shape)\nprint("Means (should be ≈0):", X_norm.mean(axis=0).round(3))\nprint("Stds  (should be ≈1):", X_norm.std(axis=0).round(3))'),
    DIVIDER,

    section(3, "Statistical analysis",
        "Bootstrapping and hypothesis testing with NumPy."),
    *example('rng = np.random.default_rng(42)\n\n# Two groups\ngroup_a = rng.normal(100, 15, 50)   # control\ngroup_b = rng.normal(108, 15, 50)   # treatment\n\nprint(f"Group A: mean={group_a.mean():.1f}  std={group_a.std():.1f}")\nprint(f"Group B: mean={group_b.mean():.1f}  std={group_b.std():.1f}")\n\n# Permutation test (is the difference real?)\nobs_diff = group_b.mean() - group_a.mean()\ncombined = np.concatenate([group_a, group_b])\nn_a = len(group_a)\n\nn_perm = 10000\ndiffs = np.empty(n_perm)\nfor i in range(n_perm):\n    perm = rng.permutation(combined)\n    diffs[i] = perm[:n_a].mean() - perm[n_a:].mean()\n\np_value = (np.abs(diffs) >= abs(obs_diff)).mean()\nprint(f"Observed diff: {obs_diff:.2f}  p-value: {p_value:.4f}")'),
    DIVIDER,

    section(4, "Random walk simulation",
        "A 2-D random walk — each step is ±1 in x or y."),
    *example('rng = np.random.default_rng(7)\nn_steps = 10000\n\n# Each step: random direction from {left,right,up,down}\nstep_choices = np.array([[-1,0],[1,0],[0,-1],[0,1]])\nstep_idx = rng.integers(0, 4, n_steps)\nsteps = step_choices[step_idx]        # (n_steps, 2)\n\npath = np.cumsum(steps, axis=0)       # running position\n\nprint("Final position:", path[-1])\nprint("Max distance from origin:", np.sqrt((path**2).sum(axis=1)).max().round(2))'),

    tricks([
        "Pre-compute as much as possible outside loops — even permutation tests can be vectorised.",
        "Use `np.column_stack` to build feature matrices from 1-D arrays.",
        "`np.apply_along_axis` as a last resort — prefer broadcasting for performance.",
        "For simulation, pre-generate all random numbers at once — much faster than per-step.",
    ]),

    facts([
        "A random walk in 1-D or 2-D is **recurrent** — it will return to the origin eventually.",
        "The permutation test is a non-parametric hypothesis test — no normality assumption needed.",
        "Feature normalisation is crucial for distance-based ML algorithms (KNN, SVM, PCA).",
        "Pre-generating random numbers is O(n) but calling `rng.integers(1)` n times is O(n) with huge Python overhead.",
    ]),

    pitfalls([
        "Don't call random generators inside tight loops — generate all samples at once.",
        "z-score normalisation requires `ddof=0` or `ddof=1` consistently — match your ML library's convention.",
        "Permutation tests can give misleading p-values with very small samples (n < 10).",
    ]),

    *practice(
        warmup=[
            "Simulate 1000 temperature readings with noise and 10 missing values (-999). Clean them.",
            "Build a feature matrix from 3 numeric arrays using `column_stack`.",
            "Z-score normalise a feature matrix.",
        ],
        core=[
            "Simulate 5000 steps of a 1-D random walk. Compute the path and final position.",
            "Compute a 95% bootstrap CI for the mean of a 50-element sample.",
            "Run a permutation test on two groups — report the p-value.",
            "Detect outliers in a cleaned dataset (values > 3 standard deviations).",
        ],
        challenge=[
            "Simulate 100 independent 2-D random walks for 1000 steps each; compute the mean distance from origin over time.",
            "Build an end-to-end pipeline: generate synthetic data → clean → engineer features → normalise → compute pairwise distances.",
            "Monte Carlo integration: estimate `∫₀¹ x² dx` using 1 000 000 random samples.",
        ],
    ),
    solutions("""import numpy as np

rng = np.random.default_rng(42)
temp = 20 + rng.normal(0,1,1000)
temp[rng.integers(0,1000,10)] = -999
clean = temp[temp != -999]
print(len(clean), clean.mean().round(2))

h = rng.normal(170,10,200); w = rng.normal(70,12,200); a = rng.integers(20,65,200)
X = np.column_stack([h,w,a]).astype(float)
X_norm = (X - X.mean(axis=0)) / X.std(axis=0)
print(X_norm.mean(axis=0).round(3))

# 1-D random walk
steps = rng.choice([-1,1], 5000)
path = np.cumsum(steps)
print("final pos:", path[-1], "max:", np.abs(path).max())

# Bootstrap CI
sample = rng.normal(100,15,50)
boot = np.array([rng.choice(sample, 50, replace=True).mean() for _ in range(10000)])
print(f"95% CI: [{np.percentile(boot,2.5):.2f}, {np.percentile(boot,97.5):.2f}]")

# Permutation test
a = rng.normal(100,15,50); b = rng.normal(108,15,50)
obs = b.mean() - a.mean()
combined = np.concatenate([a,b])
diffs = np.array([rng.permutation(combined)[:50].mean() - rng.permutation(combined)[50:].mean() for _ in range(5000)])
print("p-value:", (np.abs(diffs) >= abs(obs)).mean())

# Monte Carlo integration of x^2 from 0 to 1
x = rng.uniform(0, 1, 1_000_000)
print("integral =", (x**2).mean().round(5), " (true=0.33333)")
"""),

    quiz([
        ("Fastest way to generate all random numbers for a simulation?", "Call `rng.xxx(n)` once before the loop — not `rng.xxx(1)` per iteration."),
        ("What is a permutation test?", "A non-parametric test: shuffle labels repeatedly and count how often the null is as extreme as observed."),
        ("What does z-score normalisation do?", "Shifts mean to 0 and scales std to 1 for each feature."),
        ("Why pre-allocate output arrays?", "Avoids repeated allocation inside loops — much faster."),
    ]),

    recap([
        "Clean → engineer features → normalise — the standard NumPy ML prep pipeline.",
        "Pre-generate random numbers for simulations — avoid per-step random calls.",
        "Bootstrap and permutation tests require only `rng.choice` and `rng.permutation`.",
        "Monte Carlo = sample → evaluate → average — works for integration, probability, and more.",
    ]),

    next_lesson("20", "Mega Practice"),
])

print("\nNumPy Part 3 (lessons 15-19) built in", ROOT.resolve())
