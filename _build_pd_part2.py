"""Pandas notebooks Part 2 — lessons 08-14 (cleaning, transforming, analysis)."""
from _pd_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, ROOT,
)

# =============================================================================
# 08 — Handling Missing Data
# =============================================================================
build_notebook("08_Missing_Data.ipynb", [
    banner("08", "Handling Missing Data",
           "Real data is never perfect — learn to detect, fill, and drop NaN.",
           learn=[
               "Detect missing values with `isna` / `notna`",
               "Drop rows/columns with `dropna`",
               "Fill missing values: constant, forward-fill, back-fill, interpolation",
               "Strategies for imputation (mean, median, mode)",
           ],
           prereq=["DataFrame", "viewing & inspecting"]),
    DIVIDER,

    section(1, "What is a missing value?",
        "| Representation | When you see it |\n"
        "|----------------|----------------|\n"
        "| `NaN` | float missing (default in pandas) |\n"
        "| `pd.NA` | nullable integer/boolean/string |\n"
        "| `None` | Python None, treated as NaN in numeric context |\n"
        "| `pd.NaT` | missing datetime |\n"),
    *example('import pandas as pd\nimport numpy as np\n\ndf = pd.DataFrame({\n    "name":   ["Alice","Bob","Cara","Dan","Eve"],\n    "age":    [25, None, 22, 35, 28],\n    "salary": [70000, 50000, None, 60000, None],\n    "dept":   ["Eng", None, "Eng", "Sales", "HR"],\n})\nprint(df)\nprint(df.dtypes)'),
    DIVIDER,

    section(2, "Detecting missing data",
        "Always start here — know the extent before acting."),
    *example('print(df.isna())               # boolean DataFrame\nprint(df.isna().sum())         # count per column\nprint(df.isna().mean() * 100)  # % per column\nprint(df.notna().sum())        # non-null count\nprint(df.isna().any(axis=1))   # rows with ANY NaN\nprint(df[df.isna().any(axis=1)])  # show those rows'),
    DIVIDER,

    section(3, "`dropna` — remove rows/columns",
        "`how=\"any\"` drops if ANY value is NaN (default); `how=\"all\"` only if ALL are NaN."),
    *example('print(df.dropna())                       # drop rows with ANY NaN\nprint(df.dropna(how="all"))              # drop rows where ALL are NaN\nprint(df.dropna(subset=["salary"]))      # drop only if salary is NaN\nprint(df.dropna(axis=1))                 # drop columns with ANY NaN\nprint(df.dropna(thresh=3))               # keep rows with at least 3 non-NaN'),
    DIVIDER,

    section(4, "`fillna` — fill missing values",
        "Replace NaN with a constant, a computed value, or a method."),
    *example('# Constant fill\nprint(df.fillna(0))\nprint(df.fillna({"age": df["age"].mean(), "dept": "Unknown"}))\n\n# Forward-fill (use the previous valid value)\ndf2 = pd.DataFrame({"v":[1.0, None, None, 4.0, None]})\nprint(df2.fillna(method="ffill"))\n\n# Back-fill\nprint(df2.fillna(method="bfill"))\n\n# Limit how many consecutive NaN to fill\nprint(df2.ffill(limit=1))'),
    DIVIDER,

    section(5, "Interpolation",
        "Fill NaN by estimating from surrounding values — great for time series."),
    *example('s = pd.Series([1.0, None, None, 4.0, 5.0, None, 8.0])\nprint(s.interpolate())                    # linear (default)\nprint(s.interpolate(method="polynomial", order=2))  # polynomial\nprint(s.interpolate(limit=1, limit_direction="both"))'),
    DIVIDER,

    section(6, "Imputation strategies",
        "Rule of thumb: choose a strategy that makes domain sense, not just the easiest."),
    *example('df3 = df.copy()\n# Mean imputation for numeric\ndf3["age"] = df3["age"].fillna(df3["age"].mean())\ndf3["salary"] = df3["salary"].fillna(df3["salary"].median())\n# Mode imputation for categorical\ndf3["dept"] = df3["dept"].fillna(df3["dept"].mode()[0])\nprint(df3)\nprint(df3.isna().sum())   # should be all zeros'),

    tricks([
        "`df.fillna(method='ffill').fillna(method='bfill')` fills NaN from both sides.",
        "`df.assign(col=df.col.fillna(df.col.median()))` — chainable imputation.",
        "`pd.api.types.is_float_dtype(s)` to check if NaN can exist in a column.",
        "`df.dropna(thresh=len(df)*0.5, axis=1)` drops columns with > 50% missing.",
        "`s.where(s.notna(), other_series)` replaces NaN with values from another Series.",
    ]),

    facts([
        "In pandas, `float` columns are used for integers with NaN because `NaN` is a float — introducing `pd.NA` (pandas 1.0+) changed this.",
        "`None` and `np.nan` are both treated as missing in numeric columns but behave differently in object columns.",
        "Forward-fill (`ffill`) is the standard imputation for time series stock prices — assumes last known price until next.",
    ]),

    pitfalls([
        "Mean imputation reduces variance — use with caution in ML pipelines.",
        "`dropna(inplace=True)` modifies the DataFrame in place — hard to undo; prefer `df = df.dropna()`.",
        "Filling with 0 makes sense for counts but is **wrong** for prices/temperatures.",
        "`df['col'].fillna(df['col'].mean())` recalculates mean including NaN rows — always fine because NaN is excluded from mean automatically.",
    ]),

    *practice(
        warmup=[
            "Create a DataFrame with 3 NaN values. Print `isna().sum()`.",
            "Drop all rows with any NaN.",
            "Fill NaN in a numeric column with the column mean.",
        ],
        core=[
            "Fill NaN in a string column with `'Unknown'`.",
            "Use `ffill` to fill a time series with missing values, then `bfill` for leading NaN.",
            "Drop columns where more than 50% of values are missing.",
            "After filling all NaN, verify with `isna().sum()`.",
        ],
        challenge=[
            "Load a CSV, compute missing% per column, then apply strategy: mean for numeric, mode for categorical, 'Unknown' for free text.",
            "Interpolate a time-indexed Series linearly and compare to ffill — plot or print side-by-side.",
            "Write a function `impute(df)` that auto-detects dtypes and applies appropriate fill strategy.",
        ],
    ),
    solutions("""import pandas as pd, numpy as np

df = pd.DataFrame({"a":[1,None,3,None],"b":["x",None,"z","w"],"c":[10,20,None,40]})
print(df.isna().sum())
print(df.dropna())
df["a"] = df["a"].fillna(df["a"].mean())
df["b"] = df["b"].fillna("Unknown")

ts = pd.Series([1.0,None,None,4.0,None,6.0])
print(ts.ffill().bfill())

thresh = int(0.5 * len(df))
df_clean = df.dropna(axis=1, thresh=thresh)
print(df.isna().sum())

# Challenge — impute function
def impute(df):
    result = df.copy()
    for col in result.columns:
        if pd.api.types.is_numeric_dtype(result[col]):
            result[col] = result[col].fillna(result[col].median())
        else:
            mode = result[col].mode()
            result[col] = result[col].fillna(mode[0] if len(mode) else "Unknown")
    return result
print(impute(df))
"""),

    quiz([
        ("Three ways to fill NaN?", "Constant (`fillna(v)`), forward-fill (`ffill`), interpolation."),
        ("How to drop columns with > 50% NaN?", "`df.dropna(thresh=len(df)*0.5, axis=1)`."),
        ("Why avoid mean imputation in ML?", "It reduces variance and can distort model training."),
        ("`dropna(how='all')` does what?", "Only drops rows where EVERY value is NaN."),
    ]),

    recap([
        "`isna().sum()` — always your first step.",
        "`dropna(subset=[...])` — targeted removal.",
        "`fillna({col: strategy})` — column-specific fill.",
        "ffill → interpolate → median/mode imputation — ordered by how much info you have.",
    ]),

    next_lesson("09", "Data Types and Conversion"),
])


# =============================================================================
# 09 — Data Types & Conversion
# =============================================================================
build_notebook("09_Data_Types.ipynb", [
    banner("09", "Data Types and Conversion",
           "Wrong dtypes = wrong results. Fix them early.",
           learn=[
               "pandas dtype zoo: int, float, object, bool, datetime, category",
               "Convert with `astype`, `pd.to_numeric`, `pd.to_datetime`",
               "Categorical dtype — memory savings and ordered categories",
               "Nullable integer and string dtypes (pandas 1.0+)",
           ],
           prereq=["DataFrame", "missing data"]),
    DIVIDER,

    section(1, "The dtype zoo",
        "| pandas dtype | Python | Use for |\n"
        "|--------------|--------|---------|\n"
        "| `int64` | int | whole numbers (no NaN) |\n"
        "| `Int64` | int | whole numbers (nullable!) |\n"
        "| `float64` | float | decimals or int with NaN |\n"
        "| `object` | str / mixed | strings and mixed types |\n"
        "| `string` | str | pandas string array (fast) |\n"
        "| `bool` | bool | True/False (no NaN) |\n"
        "| `boolean` | bool | nullable boolean |\n"
        "| `datetime64[ns]` | datetime | timestamps |\n"
        "| `category` | Categorical | low-cardinality strings |\n"),
    *example('import pandas as pd\nimport numpy as np\n\ndf = pd.DataFrame({\n    "age":     ["25","30","22","35"],\n    "salary":  ["70000","50000","abc","60000"],\n    "is_mgr":  ["True","False","True","False"],\n    "joined":  ["2020-01-15","2019-06-01","2021-03-20","2018-11-05"],\n    "dept":    ["Eng","HR","Eng","Sales"],\n})\nprint(df.dtypes)   # all object!'),
    DIVIDER,

    section(2, "`astype` — the basic converter",
        "Direct cast — will raise if conversion fails."),
    *example('df["age"]   = df["age"].astype(int)\ndf["is_mgr"] = df["is_mgr"].map({"True":True,"False":False})\ndf["dept"]  = df["dept"].astype("category")\nprint(df.dtypes)\nprint(df["dept"].cat.categories)\nprint(df.memory_usage(deep=True))'),
    DIVIDER,

    section(3, "`pd.to_numeric` — safe numeric conversion",
        "`errors='coerce'` turns bad values into NaN instead of raising."),
    *example('s = pd.Series(["1","2","abc","4","5.5"])\nprint(pd.to_numeric(s, errors="coerce"))   # abc → NaN\nprint(pd.to_numeric(s, errors="ignore"))   # leave bad values as-is\n\n# Downcast to save memory\nprint(pd.to_numeric(s, errors="coerce", downcast="integer"))'),
    DIVIDER,

    section(4, "`pd.to_datetime` — parse dates",
        "Handles most common date formats automatically."),
    *example('dates = pd.Series(["2020-01-15","2019-06-01","21/03/2021","Nov 5, 2018"])\nprint(pd.to_datetime(dates))                  # auto-detect\nprint(pd.to_datetime(dates, dayfirst=True))   # for DD/MM/YYYY\nprint(pd.to_datetime(dates, errors="coerce")) # NaT for unparseable\n\n# Custom format\nprint(pd.to_datetime(["20200115","20190601"], format="%Y%m%d"))'),
    DIVIDER,

    section(5, "Categorical dtype",
        "Use for low-cardinality strings — saves memory and enables ordering."),
    *example('# Compare memory\ns_obj = pd.Series(["Eng","HR","Eng","Sales","HR"] * 10000)\ns_cat = s_obj.astype("category")\nprint(f"object  : {s_obj.memory_usage(deep=True):,} bytes")\nprint(f"category: {s_cat.memory_usage(deep=True):,} bytes")\n\n# Ordered category\nfrom pandas import CategoricalDtype\nsize_order = CategoricalDtype(["S","M","L","XL"], ordered=True)\nsizes = pd.Series(["M","XL","S","L","M"]).astype(size_order)\nprint(sizes)\nprint(sizes > "M")   # comparison using order'),
    DIVIDER,

    section(6, "Nullable dtypes (pandas 1.0+)",
        "Use `Int64`, `Float64`, `boolean`, `string` for nullable columns — no more float-for-integers!"),
    *example('s_int  = pd.array([1, 2, pd.NA, 4], dtype="Int64")\ns_bool = pd.array([True, False, pd.NA, True], dtype="boolean")\ns_str  = pd.array(["a","b",pd.NA,"d"], dtype="string")\nprint(s_int + 1)   # NaN-safe integer arithmetic!\nprint(s_str.str.upper())'),

    tricks([
        "`df.convert_dtypes()` auto-upgrades to nullable dtypes — great for new datasets.",
        "`df.select_dtypes(include=\"number\")` / `exclude=\"object\"` selects by dtype group.",
        "`df[col].astype(\"category\").cat.codes` gives integer codes — useful for ML.",
        "`pd.to_numeric(s, downcast=\"integer\")` automatically picks the smallest int dtype.",
        "Use `df.dtypes.value_counts()` after loading any CSV to spot dtype surprises.",
    ]),

    facts([
        "The `object` dtype is pandas' catch-all — it stores Python objects, not C arrays, so it's slow.",
        "Categorical dtype stores only unique values once — 10M rows of 5 unique strings → 5 strings + 10M small ints.",
        "`pd.to_datetime` can parse ~20 common formats automatically, but explicit `format=` is 50× faster for large data.",
        "pandas 2.0 defaults to `int64` (non-nullable) but `convert_dtypes()` upgrades to nullable `Int64`.",
    ]),

    pitfalls([
        "Numeric column stored as `object` will silently give wrong results for `mean()`, `sum()` etc.",
        "`astype(int)` on a column with NaN raises — use `pd.to_numeric(errors='coerce')` first.",
        "Ordered categorical comparisons only work if the category type was created with `ordered=True`.",
        "`df[col].astype(str)` turns NaN into the string `'nan'` — handle missing before casting.",
    ]),

    *practice(
        warmup=[
            "Load a CSV where numbers came in as strings. Convert them with `astype`.",
            "Convert a date string column to datetime.",
            "Convert a low-cardinality string column to `category`.",
        ],
        core=[
            "Use `pd.to_numeric(errors='coerce')` on a messy column; count the NaN produced.",
            "Create an ordered `CategoricalDtype` for sizes S < M < L < XL and compare.",
            "Use `convert_dtypes()` on a fresh DataFrame and show before/after dtypes.",
            "Show memory savings from converting an object column to category (use `.memory_usage(deep=True)`).",
        ],
        challenge=[
            "Write a function `fix_dtypes(df)` that auto-converts: numeric strings → numeric, date-looking strings → datetime, low-cardinality strings → category.",
            "Use `pd.to_datetime` with a custom format string and benchmark vs auto-detection for 100 000 rows.",
            "Demonstrate that `Int64` (nullable) lets you do integer arithmetic with NaN while `int64` does not.",
        ],
    ),
    solutions("""import pandas as pd, numpy as np

df = pd.DataFrame({"age":["25","30","22"],"score":["88","abc","92"],"date":["2020-01-01","2021-06-15","bad"]})

df["age"] = df["age"].astype(int)
df["score_n"] = pd.to_numeric(df["score"], errors="coerce")
df["date_dt"] = pd.to_datetime(df["date"], errors="coerce")
print(df.dtypes)

# Category
s = pd.Series(["Eng","HR","Eng","Sales"] * 10000)
print("before:", s.memory_usage(deep=True))
s = s.astype("category")
print("after :", s.memory_usage(deep=True))

# Ordered
from pandas import CategoricalDtype
od = CategoricalDtype(["S","M","L","XL"], ordered=True)
sizes = pd.Series(["M","XL","S","L","M"]).astype(od)
print(sizes > "M")

# convert_dtypes
raw = pd.DataFrame({"a":[1,2,3],"b":[1.0,None,3.0],"c":["x","y","z"]})
print(raw.dtypes)
print(raw.convert_dtypes().dtypes)

# Nullable int
a = pd.array([1,2,pd.NA,4], dtype="Int64")
b = pd.array([10,20,30,40], dtype="Int64")
print(a + b)
"""),

    quiz([
        ("Why is `object` dtype slow?", "It stores Python objects, not packed C arrays — no SIMD vectorisation."),
        ("How to convert safely with bad values?", "`pd.to_numeric(s, errors='coerce')` — bad → NaN."),
        ("When to use Categorical dtype?", "When a column has low cardinality (< ~50 unique values in millions of rows)."),
        ("Difference `int64` vs `Int64`?", "`int64` cannot hold NaN; `Int64` (capital I) is nullable."),
    ]),

    recap([
        "Always check `dtypes` after loading — object columns masquerading as numbers are a silent bug.",
        "`pd.to_numeric(errors='coerce')` and `pd.to_datetime(errors='coerce')` are safe converters.",
        "Categorical saves huge memory for low-cardinality strings.",
        "`convert_dtypes()` auto-upgrades to nullable dtypes in one call.",
    ]),

    next_lesson("10", "String Operations"),
])


# =============================================================================
# 10 — String Operations
# =============================================================================
build_notebook("10_String_Operations.ipynb", [
    banner("10", "String Operations",
           "The `str` accessor — all your string tools, vectorised.",
           learn=[
               "Access string methods via the `.str` accessor",
               "Clean: strip, lower, replace, split",
               "Extract patterns with regex via `.str.extract` / `.str.findall`",
               "Common text-cleaning workflow",
           ],
           prereq=["Series", "data types"]),
    DIVIDER,

    section(1, "The `.str` accessor",
        "Any Python string method is available on a string Series via `.str.method_name()`.  "
        "Returns NaN for missing values — no errors."),
    *example('import pandas as pd\n\ns = pd.Series(["  Alice Smith  ", "bob JONES", "Cara O\'Brien", None])\n\nprint(s.str.strip())          # remove leading/trailing whitespace\nprint(s.str.lower())          # lowercase\nprint(s.str.upper())          # uppercase\nprint(s.str.title())          # Title Case\nprint(s.str.len())            # length\nprint(s.str.strip().str.lower())   # chaining'),
    DIVIDER,

    section(2, "Contains, startswith, endswith",
        "Returns a boolean Series — use as a filter mask."),
    *example('s = pd.Series(["Python 3","pandas 1.5","NumPy","Python 2","sklearn"])\n\nprint(s.str.contains("Python"))                     # default case-sensitive\nprint(s.str.contains("python", case=False))          # case-insensitive\nprint(s.str.contains(r"\\d"))                         # regex: has a digit\nprint(s.str.startswith("Pan", na=False))             # na=False keeps NaN as False\nprint(s.str.endswith(".5"))'),
    DIVIDER,

    section(3, "Replace and remove",
        "Supports both fixed strings and regex."),
    *example('emails = pd.Series(["alice@example.com","Bob@Example.COM","cara.smith@test.org"])\n\n# Remove domain\nprint(emails.str.replace(r"@.*","", regex=True))\n\n# Normalise to lowercase\nprint(emails.str.lower())\n\n# Remove non-alpha characters\nnames = pd.Series(["Al!ce","B0b","C@ra","Dan-123"])\nprint(names.str.replace(r"[^a-zA-Z]","", regex=True))'),
    DIVIDER,

    section(4, "Split and expand",
        "`str.split` can return a list or expand into multiple columns."),
    *example('full_names = pd.Series(["Alice Smith","Bob Jones","Cara O\'Brien"])\n\nprint(full_names.str.split())            # list of tokens\nprint(full_names.str.split(expand=True)) # two separate columns\n\n# Split on delimiter\ncsv_like = pd.Series(["2024-01-15","2023-06-30","2022-12-01"])\nprint(csv_like.str.split("-", expand=True).rename(columns={0:"year",1:"month",2:"day"}))'),
    DIVIDER,

    section(5, "`str.extract` — named regex groups",
        "Extracts sub-strings matched by a regex with named groups."),
    *example('s = pd.Series(["Alice 25","Bob 30","Cara 22","Dan"])\n\n# Named groups become column names\nprint(s.str.extract(r"(?P<name>[A-Za-z]+)\\s*(?P<age>\\d*)"))  \n\n# Extract phone numbers from messy text\nphones = pd.Series(["Call 555-1234 now","Reach at 555-9876","No phone"])\nprint(phones.str.extract(r"(\\d{3}-\\d{4})"))'),
    DIVIDER,

    section(6, "Common text-cleaning workflow",
        "A real pipeline for dirty string data."),
    *example('raw = pd.Series([\n    "  ALICE SMITH   ", "bob jones\\n", None,\n    "CARA  O\'BRIEN ", "  dan brown  ",\n])\nclean = (\n    raw\n    .str.strip()                    # remove whitespace\n    .str.lower()                    # normalise case\n    .str.replace(r"\\s+", " ", regex=True)  # collapse spaces\n    .str.title()                    # Title Case\n)\nprint(clean)'),

    tricks([
        "`s.str.get(0)` extracts the first character — same as `s.str[0]` with indexing.",
        "`s.str.pad(10, fillchar='*')` pads to width with a character.",
        "`s.str.cat(sep=', ')` joins all strings in a Series into one string.",
        "`s.str.count(r'\\d')` counts regex matches per element — great for validation.",
        "`s.str.normalize('NFC')` Unicode normalisation — crucial for non-English text.",
        "`s.str.encode('utf-8')` / `.str.decode('utf-8')` for bytes handling.",
    ]),

    facts([
        "The `str` accessor was inspired by R's `stringr` package.",
        "All `.str` methods propagate NaN — you never need to `fillna('')` before stringing.",
        "`.str.extract` vs `.str.findall` — `extract` returns first match as columns; `findall` returns all matches as a list.",
        "pandas `string` dtype (not `object`) uses a dedicated string array — faster `.str` operations.",
    ]),

    pitfalls([
        "`.str.replace('a', 'b')` — in pandas >= 1.2, strings are treated as regex by default; pass `regex=False` for literal replacement.",
        "`s.str.split().str[0]` chains accessors — valid but can be slow on large data.",
        "An `object` column with mixed types (int + str) will produce NaN on most `.str` calls.",
        "`str.extract` returns NaN for non-matching rows — always check your regex on a sample.",
    ]),

    *practice(
        warmup=[
            "Lowercase a Series of names, strip whitespace, and title-case them.",
            "Count how many names contain the letter `'a'` (case-insensitive).",
            "Split `'first_last'` formatted strings into two columns.",
        ],
        core=[
            "Extract usernames from a list of email addresses (text before `@`).",
            "Remove all non-alphanumeric characters from a product-code Series.",
            "Replace multiple consecutive spaces with one space in a text column.",
            "Use `str.extract` to pull area codes from phone numbers like `(555) 123-4567`.",
        ],
        challenge=[
            "Parse a 'messy dates' column like `'Jan 5, 2024'` / `'5-Jan-24'` / `'2024/01/05'` using regex and normalise to `YYYY-MM-DD`.",
            "From a free-text column, extract all email addresses using a regex.",
            "Write a `clean_text(s)` function: strip, lowercase, collapse spaces, remove punctuation — chain it with `.pipe` on a Series.",
        ],
    ),
    solutions("""import pandas as pd

s = pd.Series(["  Alice SMITH  ", "  BOB jones ", " cara O'Brien "])
print(s.str.strip().str.lower().str.title())
print(s.str.contains("a", case=False).sum())

names = pd.Series(["alice_smith","bob_jones","cara_brien"])
print(names.str.split("_", expand=True).rename(columns={0:"first",1:"last"}))

emails = pd.Series(["alice@example.com","bob@test.org","cara@dev.io"])
print(emails.str.extract(r"([^@]+)@")[0])

codes = pd.Series(["AB-123!","XY_456#","MN 789@"])
print(codes.str.replace(r"[^a-zA-Z0-9]","",regex=True))

texts = pd.Series(["hello   world","foo  bar   baz"])
print(texts.str.replace(r"\\s+"," ",regex=True))

phones = pd.Series(["(555) 123-4567","(212) 999-0000"])
print(phones.str.extract(r"\\((\\d{3})\\)")[0])

# Challenge
def clean_text(s):
    return (s.str.strip()
             .str.lower()
             .str.replace(r"\\s+", " ", regex=True)
             .str.replace(r"[^\\w\\s]", "", regex=True))

raw = pd.Series(["  Hello, World!  ", "  FOO   BAR!!!  "])
print(clean_text(raw))
"""),

    quiz([
        ("How to filter rows where a string column contains 'abc'?", "`df[df['col'].str.contains('abc')]`."),
        ("How to extract text before '@' in emails?", "`s.str.extract(r'([^@]+)@')[0]` or `s.str.split('@').str[0]`."),
        ("Why pass `regex=False` to `str.replace`?", "To treat the pattern as a literal string, not a regex."),
        ("`str.extract` vs `str.findall`?", "`extract` → first match as DataFrame columns; `findall` → all matches as list per row."),
    ]),

    recap([
        "`.str` accessor — all Python string methods, NaN-safe, vectorised.",
        "Clean pipeline: `strip → lower → replace whitespace → title`.",
        "`str.contains(regex)` for masks, `str.extract(groups)` for parsing.",
        "Pass `regex=False` when replacing literal strings to avoid surprises.",
    ]),

    next_lesson("11", "Apply, Map and Pipe"),
])


# =============================================================================
# 11 — Apply, Map & Pipe
# =============================================================================
build_notebook("11_Apply_Map_Pipe.ipynb", [
    banner("11", "Apply, Map and Pipe",
           "Apply any Python function to your data — row by row, column by column.",
           learn=[
               "`apply` — row-wise or column-wise functions",
               "`map` — element-wise on a Series",
               "`applymap` / `map` on DataFrame (element-wise)",
               "`pipe` — chain full-DataFrame transformations",
               "When NOT to use apply (and what to use instead)",
           ],
           prereq=["Series", "DataFrame"]),
    DIVIDER,

    section(1, "`Series.map` — element-wise transforms",
        "Replace each value using a function, dict, or Series lookup."),
    *example('import pandas as pd\nimport numpy as np\n\ns = pd.Series([1, 2, 3, 4, 5])\n\n# With a function\nprint(s.map(lambda x: x ** 2))\n\n# With a dict (lookup table)\ngrade_map = {1:"F", 2:"D", 3:"C", 4:"B", 5:"A"}\nprint(s.map(grade_map))\n\n# With another Series (index-aligned lookup)\nnames = pd.Series({1:"Alice",2:"Bob",3:"Cara",4:"Dan",5:"Eve"})\nprint(s.map(names))'),
    DIVIDER,

    section(2, "`Series.apply` — any function on elements",
        "Like `map` but also works with functions that return Series (expanding to multiple columns)."),
    *example('df = pd.DataFrame({"score":[88, 72, 91, 66, 84]})\n\n# Grade assignment\ndf["grade"] = df["score"].apply(lambda x: "A" if x>=90 else "B" if x>=80 else "C")\n\n# Return a Series → expands into columns\ndef classify(x):\n    return pd.Series({"band": "High" if x>=85 else "Low", "pass": x>=70})\n\nprint(pd.concat([df, df["score"].apply(classify)], axis=1))'),
    DIVIDER,

    section(3, "`DataFrame.apply` — column-wise or row-wise",
        "`axis=0` (default) applies along rows (result per column); `axis=1` applies across columns (result per row)."),
    *example('df = pd.DataFrame({\n    "math":  [80, 90, 70, 60],\n    "sci":   [75, 85, 90, 55],\n    "eng":   [88, 72, 68, 78],\n})\n\n# Per column (axis=0) — column statistics\nprint(df.apply("mean"))         # same as df.mean()\nprint(df.apply(lambda col: col.max() - col.min()))\n\n# Per row (axis=1) — row statistics\ndf["total"] = df.apply(sum, axis=1)   # or df.sum(axis=1)\ndf["avg"]   = df.apply("mean", axis=1)\ndf["grade"] = df.apply(\n    lambda row: "Pass" if row["math"]>=70 and row["sci"]>=70 else "Fail",\n    axis=1\n)\nprint(df)'),
    DIVIDER,

    section(4, "`DataFrame.map` (was `applymap` before pandas 2.1)",
        "Element-wise function on every cell of the DataFrame."),
    *example('df = pd.DataFrame({"a":[1.1111, 2.2222], "b":[3.3333, 4.4444]})\n\n# Round every cell to 2 decimal places\nprint(df.map(lambda x: round(x, 2)))\n\n# Mark cells above threshold\nprint(df.map(lambda x: "HIGH" if x > 2.5 else "low"))'),
    DIVIDER,

    section(5, "`pipe` — chain full-DataFrame transforms",
        "Pass the whole DataFrame through a function — keeps method chains clean."),
    *example('def normalize(df, cols):\n    for c in cols:\n        df[c] = (df[c] - df[c].min()) / (df[c].max() - df[c].min())\n    return df\n\ndef add_total(df):\n    df["total"] = df.filter(regex="score").sum(axis=1)\n    return df\n\ndf = pd.DataFrame({"score1":[80,90,70],"score2":[75,85,90],"name":["A","B","C"]})\nresult = (df\n    .pipe(normalize, ["score1","score2"])\n    .pipe(add_total)\n)\nprint(result.round(3))'),
    DIVIDER,

    section(6, "When NOT to use apply",
        "Vectorised pandas/numpy operations are 10–100× faster than apply."),
    *example('import time\nn = 100_000\ndf = pd.DataFrame({"x": range(n)})\n\n# Slow: row-wise apply\nt0 = time.perf_counter()\ndf["slow"] = df["x"].apply(lambda x: x * 2)\nprint(f"apply: {time.perf_counter()-t0:.4f}s")\n\n# Fast: vectorised\nt0 = time.perf_counter()\ndf["fast"] = df["x"] * 2\nprint(f"vector: {time.perf_counter()-t0:.4f}s")'),

    tricks([
        "`apply(func, result_type='expand')` auto-expands a returned tuple/list into columns.",
        "`np.vectorize(func)(df['col'].values)` is faster than `apply` for simple math.",
        "`df.assign(col=lambda d: d['a'] + d['b'])` is `apply`-free and chainable.",
        "`pd.cut` / `pd.qcut` replaces common `apply(lambda x: bin(x))` patterns.",
        "`np.where(cond, a, b)` replaces `apply(lambda x: a if cond else b)` — 50× faster.",
    ]),

    facts([
        "`DataFrame.applymap` was renamed to `DataFrame.map` in pandas 2.1 — both work temporarily.",
        "`apply` is not magic — it's a Python `for` loop under the hood; vectorised ops use C.",
        "`pipe` was inspired by Unix pipes and R's `%>%` operator — introduced in pandas 0.16.",
    ]),

    pitfalls([
        "Using `apply(lambda row: ..., axis=1)` on large DataFrames — often 100× slower than vectorised equiv.",
        "Returning a `Series` from `apply` when you meant to return a scalar — produces a DataFrame you didn't expect.",
        "`map` with a dict leaves values NOT in the dict as `NaN` — use `.map(d).fillna(s)` to keep originals.",
        "Never use `applymap` with side effects — it may be called multiple times internally.",
    ]),

    *practice(
        warmup=[
            "Use `map` to convert a numeric grade column to letter grades with a dict.",
            "Use `apply` on a column to return `'Pass'` / `'Fail'` based on a threshold.",
            "Use `df.map(lambda x: round(x, 1))` on a float DataFrame.",
        ],
        core=[
            "Use `apply(axis=1)` to compute each row's max minus min.",
            "Use `pipe` to apply two transformation functions in sequence.",
            "Benchmark `apply(lambda x: x*2)` vs `*2` vectorised on 500 000 rows.",
            "Use `np.where` instead of an `apply` lambda for a conditional column.",
        ],
        challenge=[
            "Build a scoring pipeline: `pipe(normalize)` → `pipe(add_letter_grade)` → `pipe(add_rank)`.",
            "Apply a function that returns a `pd.Series` to expand one column into three.",
            "Replace ALL occurrences of `apply(axis=1)` in a small script with vectorised equivalents.",
        ],
    ),
    solutions("""import pandas as pd, numpy as np

# Map with dict
s = pd.Series([90, 80, 70, 60, 50])
grade_d = {90:"A",80:"B",70:"C",60:"D",50:"F"}
print(s.map(grade_d))

# Apply pass/fail
print(s.apply(lambda x: "Pass" if x >= 70 else "Fail"))

# DataFrame.map
df = pd.DataFrame({"a":[1.11,2.22],"b":[3.33,4.44]})
print(df.map(lambda x: round(x, 1)))

# axis=1 max-min
df2 = pd.DataFrame({"x":[1,4,2],"y":[3,2,5],"z":[2,6,1]})
df2["range"] = df2.apply(lambda row: row.max() - row.min(), axis=1)
print(df2)

# np.where
df2["grade"] = np.where(df2["x"] >= 3, "High", "Low")
print(df2)

# pipe
def norm(df):
    return (df - df.min()) / (df.max() - df.min())
def add_sum(df):
    df["total"] = df.sum(axis=1)
    return df
nums = pd.DataFrame({"a":[1,2,3],"b":[4,5,6]})
print(nums.pipe(norm).pipe(add_sum).round(3))
"""),

    quiz([
        ("Fastest way to double a numeric column?", "`df['col'] * 2` — vectorised, not `apply`."),
        ("`map` vs `apply` on a Series?", "`map` is element-wise with dict/Series lookup; `apply` can return Series expanding to columns."),
        ("What does `pipe(fn)` do?", "Passes the entire DataFrame as the first argument to `fn` — enables clean chaining."),
        ("How to replace `apply(lambda x: 'A' if x>90 else 'B')`?", "`np.where(df['col']>90, 'A', 'B')` — much faster."),
    ]),

    recap([
        "`Series.map` — element-wise, accepts dict/function/Series.",
        "`DataFrame.apply(fn, axis=1)` — row-wise, flexible, but slow.",
        "`pipe(fn)` — full-DataFrame transform, great for readable pipelines.",
        "Prefer vectorised operations over `apply` for numeric transforms.",
    ]),

    next_lesson("12", "Adding Renaming and Dropping"),
])


# =============================================================================
# 12 — Adding, Renaming & Dropping
# =============================================================================
build_notebook("12_Adding_Renaming_Dropping.ipynb", [
    banner("12", "Adding, Renaming and Dropping Columns",
           "Surgical column management — keep what you need, name it right.",
           learn=[
               "Add columns from expressions, functions, and merges",
               "Rename columns consistently",
               "Drop columns and rows safely",
               "Reorder, insert at position, and reset index",
           ],
           prereq=["DataFrame", "apply/map"]),
    DIVIDER,

    section(1, "Adding new columns",
        "Three equivalent styles — pick the one that fits your context."),
    *example('import pandas as pd\n\ndf = pd.DataFrame({"first":["Alice","Bob","Cara"],"last":["Smith","Jones","O\'Brien"],"salary":[70000,50000,80000]})\n\n# Direct assignment\ndf["full_name"] = df["first"] + " " + df["last"]\n\n# assign() — chainable, returns new DataFrame\ndf2 = df.assign(\n    bonus    = df["salary"] * 0.1,\n    total    = lambda d: d["salary"] + d["salary"] * 0.1,\n)\n\n# insert() — at a specific position\ndf3 = df.copy()\ndf3.insert(0, "id", range(1, len(df3)+1))\n\nprint(df2)\nprint(df3)'),
    DIVIDER,

    section(2, "Renaming columns",
        "Four patterns — choose based on how many columns you rename."),
    *example('df = pd.DataFrame({"A":[1,2],"B":[3,4],"C":[5,6],"full_name":["x","y"]})\n\n# Specific rename\nprint(df.rename(columns={"A":"alpha","B":"beta"}))\n\n# Function on all names\nprint(df.rename(columns=str.lower))\n\n# Overwrite all at once\ndf_copy = df.copy()\ndf_copy.columns = ["a","b","c","name"]\n\n# Clean up messy names in one line\ndf_messy = pd.DataFrame(columns=["  First Name ","Last Name!","  AGE  "])\ndf_messy.columns = df_messy.columns.str.strip().str.lower().str.replace(r"[^a-z0-9]","_",regex=True)\nprint(df_messy.columns.tolist())'),
    DIVIDER,

    section(3, "Dropping columns and rows",
        "Always prefer `columns=` kwarg over `axis=1` for readability."),
    *example('df = pd.DataFrame({"a":[1,2,3],"b":[4,5,6],"c":[7,8,9],"d":[10,11,12]})\n\n# Drop columns\nprint(df.drop(columns=["c","d"]))\nprint(df.drop(columns="a"))\n\n# Drop rows by label\nprint(df.drop(index=[0,2]))\n\n# Drop rows by condition (preferred pattern)\nprint(df[df["a"] != 2])   # keep rows where a != 2'),
    DIVIDER,

    section(4, "Reordering columns",
        "Two patterns: explicit list or computed selection."),
    *example('df = pd.DataFrame({"z":1,"a":2,"m":3,"b":4}, index=[0])\n\n# Explicit order\nprint(df[["a","b","m","z"]])\n\n# Alphabetical\nprint(df[sorted(df.columns)])\n\n# Move column to front\ncols = ["m"] + [c for c in df.columns if c != "m"]\nprint(df[cols])'),
    DIVIDER,

    section(5, "Index operations",
        "Proper index management prevents hard-to-debug alignment bugs."),
    *example('df = pd.DataFrame({"name":["Alice","Bob","Cara"],"score":[88,92,75]})\n\n# Set named index\ndf = df.set_index("name")\nprint(df)\n\n# Reset back to 0-based\nprint(df.reset_index())         # puts name back as column\nprint(df.reset_index(drop=True)) # discards the index'),

    tricks([
        "Clean column names one-liner: `df.columns = df.columns.str.strip().str.lower().str.replace(r'\\W+','_',regex=True)`.",
        "`df.filter(regex='^prefix_')` selects columns by prefix without listing them.",
        "`df.loc[:, ~df.columns.duplicated()]` removes duplicate column names.",
        "`pd.DataFrame(df, columns=['a','b','c'])` reindexes columns — missing ones become NaN.",
        "`df.reindex(columns=new_order)` — safe reorder that creates NaN for missing columns.",
    ]),

    facts([
        "`insert()` is the only way to add a column at a specific integer position — `assign` always appends.",
        "The `assign` method was inspired by R's `dplyr::mutate` — introduced in pandas 0.16.",
        "Column names are stored as an `Index` object — you can use Index methods on `df.columns`.",
    ]),

    pitfalls([
        "`df.drop('col', axis=1)` — easy to accidentally drop a row named `'col'`. Always use `columns=`.",
        "`df['new'] = series` — if the Series has a different index, mismatched rows → NaN.",
        "Renaming with `df.columns = [...]` silently reorders if the list is the wrong length — no error!",
        "`inplace=True` in `drop`/`rename` is being deprecated in newer pandas — always reassign.",
    ]),

    *practice(
        warmup=[
            "Add a `full_name` column by concatenating `first` and `last`.",
            "Rename `salary` to `base_pay`.",
            "Drop the `dept` column.",
        ],
        core=[
            "Use `assign` to add `bonus` (10%) and `total` (salary + bonus) in one chain.",
            "Normalise all column names: strip, lowercase, replace spaces with `_`.",
            "Insert an `id` column (1..n) at position 0.",
            "Set `name` as index, do a lookup, then reset index.",
        ],
        challenge=[
            "Write a `clean_columns(df)` function that strips, lowercases, and snake_cases all column names.",
            "Reorder columns so all numeric columns come first, then string columns.",
            "Remove all columns where every value is identical (zero variance).",
        ],
    ),
    solutions("""import pandas as pd

df = pd.DataFrame({"first":["Alice","Bob","Cara"],"last":["Smith","Jones","OBrien"],
                   "salary":[70000,50000,80000],"dept":["Eng","HR","Eng"]})

df["full_name"] = df["first"] + " " + df["last"]
df = df.rename(columns={"salary":"base_pay"})
df = df.drop(columns=["dept"])

df2 = df.assign(bonus=df["base_pay"]*0.1, total=lambda d: d["base_pay"]+d["base_pay"]*0.1)

# Normalise column names
df_m = pd.DataFrame(columns=["  First Name","Last Name!","  AGE  "])
df_m.columns = df_m.columns.str.strip().str.lower().str.replace(r"[^a-z0-9]+","_",regex=True)
print(df_m.columns.tolist())

df2.insert(0, "id", range(1,len(df2)+1))
print(df2)

# Challenge
def clean_columns(df):
    df = df.copy()
    df.columns = df.columns.str.strip().str.lower().str.replace(r"[^a-z0-9]+","_",regex=True)
    return df

# Remove zero-variance columns
import numpy as np
df3 = pd.DataFrame({"a":[1,1,1],"b":[1,2,3],"c":["x","x","x"]})
df3 = df3.loc[:, df3.nunique() > 1]
print(df3)
"""),

    quiz([
        ("How to add a column at position 2?", "`df.insert(2, 'name', values)`."),
        ("Safe way to rename columns?", "`df.rename(columns={'old':'new'})` — partial rename, no errors for missing keys."),
        ("`assign` vs direct `df['col'] = ...`?", "`assign` is chainable and returns a new DataFrame; direct assignment mutates in place."),
        ("How to remove duplicate columns?", "`df.loc[:, ~df.columns.duplicated()]`."),
    ]),

    recap([
        "Add: `df['col']=...` or chainable `df.assign(col=...)`.",
        "Rename: `rename(columns={...})` — partial, safe, readable.",
        "Drop: `drop(columns=[...])` — always use `columns=` kwarg.",
        "Clean column names in one line with `str.strip().str.lower().str.replace`.",
    ]),

    next_lesson("13", "GroupBy and Aggregation"),
])

print("\nPandas Part 2 (lessons 08-12) built in", ROOT.resolve())
