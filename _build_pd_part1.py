"""Pandas notebooks Part 1 — lessons 00-07 (foundations)."""
from _pd_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, ROOT,
)

# =============================================================================
# 00 — Roadmap
# =============================================================================
build_notebook("00_Roadmap.ipynb", [
    md("""# 🐼 Pandas Learning Roadmap

> A 20-lesson structured path from **zero to production-ready** data analysis.
> Every notebook follows the same layout — concept, examples, tricks, facts,
> pitfalls, three-tier practice, collapsible solutions, and a recap.

---

## 📚 The Curriculum

### Part 1 · Foundations
| # | Topic |
|---|-------|
| 01 | Introduction — what is pandas? Install & import |
| 02 | Series — 1-D labeled arrays |
| 03 | DataFrame — 2-D tables |
| 04 | Reading & Writing data (CSV, Excel, JSON, SQL) |
| 05 | Viewing & Inspecting data |
| 06 | Selecting & Indexing (loc, iloc, Boolean masks) |
| 07 | Filtering & Sorting |

### Part 2 · Cleaning & Transforming
| # | Topic |
|---|-------|
| 08 | Handling Missing Data |
| 09 | Data Types & Conversion |
| 10 | String Operations (`str` accessor) |
| 11 | Apply, Map & Pipe — row/column-wise functions |
| 12 | Adding, Renaming & Dropping Columns |

### Part 3 · Analysis & Aggregation
| # | Topic |
|---|-------|
| 13 | GroupBy — split-apply-combine |
| 14 | Merging, Joining & Concatenating |
| 15 | Pivot Tables & Crosstabs |
| 16 | Time Series & Dates |

### Part 4 · Visualization & Advanced
| # | Topic |
|---|-------|
| 17 | Plotting with pandas (matplotlib backend) |
| 18 | Performance & Memory Optimization |
| 19 | Best Practices, Chaining & Pitfalls |

### Part 5 · Practice
| # | Topic |
|---|-------|
| 20 | Mega Practice Workbook (50+ problems) |

---

## 🧭 How to use these notebooks
1. **Run every code cell** — then break it on purpose.
2. **Try the practice tiers in order**: 🟢 → 🟡 → 🔴.
3. Never peek at solutions until you've genuinely tried.
4. Keep a real CSV open in another tab — use it in the exercises.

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
| ℹ️  | Note |
| ⚠️ | Watch out |

---

## Setup — run once
```bash
pip install pandas numpy matplotlib openpyxl xlrd
```
"""),
])


# =============================================================================
# 01 — Introduction
# =============================================================================
build_notebook("01_Introduction.ipynb", [
    banner("01", "Introduction to Pandas",
           "The Python library that makes tabular data analysis feel natural.",
           learn=[
               "What pandas is and why every data person uses it",
               "The two core objects: `Series` and `DataFrame`",
               "How to install and import pandas",
               "A first taste — load data, peek, answer a question in 3 lines",
           ]),
    DIVIDER,

    section(1, "What is pandas?",
        "**pandas** (Panel Data + Python) is an open-source library for fast, flexible, and expressive\n"
        "data structures designed to make working with 'relational' or 'labelled' data easy.\n\n"
        "Think of it as a **supercharged spreadsheet** inside Python:\n"
        "- Load CSV / Excel / JSON / SQL in one line.\n"
        "- Clean messy data in a few chained operations.\n"
        "- Slice, group, aggregate, visualise — all in Python.\n"),
    DIVIDER,

    section(2, "Install & import",
        "```bash\npip install pandas numpy matplotlib\n```"),
    *example('import pandas as pd\nimport numpy as np\n\nprint(pd.__version__)\nprint(np.__version__)'),
    DIVIDER,

    section(3, "The two core objects",
        "| Object | Shape | Analogy |\n"
        "|--------|-------|---------|\n"
        "| `Series` | 1-D (index + values) | one spreadsheet column |\n"
        "| `DataFrame` | 2-D (rows + columns) | full spreadsheet / SQL table |"),
    *example('# Series — one column\nages = pd.Series([25, 30, 22, 35], name="age",\n                  index=["Alice","Bob","Cara","Dan"])\nprint(ages)\nprint(type(ages))'),
    *example('# DataFrame — the table you\'ll use all day\ndata = {\n    "name":  ["Alice", "Bob", "Cara", "Dan"],\n    "age":   [25, 30, 22, 35],\n    "city":  ["Paris", "Tokyo", "Paris", "London"],\n    "score": [88.5, 92.0, 75.0, 91.5],\n}\ndf = pd.DataFrame(data)\nprint(df)\nprint(df.shape, df.dtypes)'),
    DIVIDER,

    section(4, "First taste — a mini data analysis",
        "Load data → inspect → answer a question → one-liner insights."),
    *example('# Create a mini dataset\ndf = pd.DataFrame({\n    "product": ["Apple","Banana","Cherry","Apple","Banana"],\n    "qty":     [10, 20, 5, 15, 8],\n    "price":   [0.5, 0.2, 1.0, 0.5, 0.2],\n})\ndf["revenue"] = df["qty"] * df["price"]\n\n# Questions answered in one line each:\nprint(df.groupby("product")["revenue"].sum())\nprint(df.nlargest(2, "revenue"))'),

    tricks([
        "Always alias as `pd` and `np` — it's a universal convention.",
        "`pd.set_option(\"display.max_columns\", None)` to see all columns in wide DataFrames.",
        "`pd.set_option(\"display.float_format\", \"{:.2f}\".format)` for cleaner float display.",
        "In Jupyter, a DataFrame at the end of a cell auto-renders as HTML — no `print` needed.",
        "`df.head()` / `df.tail()` default to 5 rows — pass a number to change.",
    ]),

    facts([
        "pandas was created by **Wes McKinney** at AQR Capital Management in 2008 and open-sourced in 2009.",
        "The name comes from **pan**el **da**ta — a term from econometrics, not the animal.",
        "pandas underpins nearly every Python data-science workflow: Jupyter notebooks, scikit-learn, Streamlit.",
        "As of 2024, pandas 2.x uses **Apache Arrow** as a backend option — 10–100× faster for some operations.",
    ]),

    pitfalls([
        "Never import as `import pandas` — always `import pandas as pd`.",
        "pandas is not NumPy — a `DataFrame` is NOT a 2-D array, even though it looks like one.",
        "Don't iterate rows with `for i, row in df.iterrows()` for heavy lifting — it's slow.",
    ]),

    *practice(
        warmup=[
            "Import pandas; print its version.",
            "Create a `Series` of 5 city names with custom index `[1,2,3,4,5]`.",
            "Create a `DataFrame` with columns `name`, `score` for 4 students.",
        ],
        core=[
            "Add a column `grade` to the DataFrame: `A` if score ≥ 90, else `B`.",
            "Print only the rows where score > 80.",
            "Print the average score using one pandas method.",
            "Find which student has the highest score.",
        ],
        challenge=[
            "Load the `pd.util.testing` titanic dataset (hint: `pd.read_csv` from a URL) and print `shape`, `dtypes`, `head(3)`.",
            "Using only pandas, create a revenue report from a dict of `product`, `qty`, `price` — group and sum.",
            "Set `pd.set_option` so floats show with 2 decimal places, then print the DataFrame again.",
        ],
    ),
    solutions("""import pandas as pd
print(pd.__version__)

cities = pd.Series(["Paris","Tokyo","London","Sydney","NYC"], index=range(1,6))
print(cities)

df = pd.DataFrame({"name":["Alice","Bob","Cara","Dan"], "score":[88,92,75,96]})
print(df)

# Add grade
df["grade"] = df["score"].apply(lambda x: "A" if x >= 90 else "B")

# Filter
print(df[df["score"] > 80])

# Average
print(df["score"].mean())

# Top scorer
print(df.loc[df["score"].idxmax(), "name"])

# Challenge — Titanic
url = "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/titanic.csv"
titanic = pd.read_csv(url)
print(titanic.shape, titanic.dtypes, titanic.head(3))

# Revenue report
d = pd.DataFrame({"product":["Apple","Banana","Apple"],"qty":[10,20,15],"price":[0.5,0.2,0.5]})
d["revenue"] = d["qty"] * d["price"]
print(d.groupby("product")["revenue"].sum())

pd.set_option("display.float_format", "{:.2f}".format)
print(df)
"""),

    quiz([
        ("Two core pandas objects?", "`Series` (1-D) and `DataFrame` (2-D)."),
        ("What does `df.shape` return?", "A tuple `(rows, columns)`."),
        ("How do you see the first 3 rows?", "`df.head(3)`."),
        ("Who created pandas?", "Wes McKinney, in 2008."),
    ]),

    recap([
        "pandas = fast, expressive tables in Python.",
        "`Series` is a labelled 1-D array; `DataFrame` is a 2-D table.",
        "Always `import pandas as pd` — it's universal.",
        "Jupyter renders DataFrames automatically as HTML tables.",
    ]),

    next_lesson("02", "Series"),
])


# =============================================================================
# 02 — Series
# =============================================================================
build_notebook("02_Series.ipynb", [
    banner("02", "Series",
           "The 1-D building block — a NumPy array with labels.",
           learn=[
               "Create Series from lists, dicts, scalars, and NumPy arrays",
               "Index alignment — pandas' killer feature",
               "Vectorised operations, boolean masking, and `.apply`",
               "The most useful Series methods and attributes",
           ],
           prereq=["pandas intro"]),
    DIVIDER,

    section(1, "Creating a Series",
        "Every `Series` has an **index** (labels) and **values** (data)."),
    *example('import pandas as pd\nimport numpy as np\n\n# From a list — default integer index\ns1 = pd.Series([10, 20, 30, 40])\n\n# From a list + custom index\ns2 = pd.Series([10, 20, 30, 40], index=["a","b","c","d"], name="scores")\n\n# From a dict — keys become index\ns3 = pd.Series({"Alice":88, "Bob":92, "Cara":75})\n\n# From a scalar (broadcasts)\ns4 = pd.Series(5, index=range(4))\n\nprint(s2); print(s3)'),
    DIVIDER,

    section(2, "Attributes you\'ll use all the time",
        "| Attribute | Returns |\n"
        "|-----------|--------|\n"
        "| `.index`   | the Index object |\n"
        "| `.values`  | NumPy array of values |\n"
        "| `.dtype`   | data type |\n"
        "| `.name`    | Series name |\n"
        "| `.shape`   | `(n,)` tuple |\n"
        "| `.size`    | number of elements |\n"
        "| `.is_unique` | True if all values distinct |"),
    *example('s = pd.Series([88, 92, 75, 92], index=["Alice","Bob","Cara","Dan"], name="score")\nprint("index  :", s.index.tolist())\nprint("values :", s.values)\nprint("dtype  :", s.dtype)\nprint("unique?:", s.is_unique)\nprint("nunique:", s.nunique())'),
    DIVIDER,

    section(3, "Indexing & slicing",
        "Access by label (`.loc`) or position (`.iloc`)."),
    *example('s = pd.Series([10, 20, 30, 40, 50], index=["a","b","c","d","e"])\nprint(s["b"])         # label\nprint(s[1])           # position (deprecated for some dtypes — use iloc)\nprint(s.loc["b":"d"]) # label slice (INCLUSIVE on both ends!)\nprint(s.iloc[1:4])    # position slice (exclusive end)\nprint(s[["a","c","e"]])  # fancy indexing'),
    DIVIDER,

    section(4, "Vectorised operations",
        "Operations broadcast over all elements — no loops needed."),
    *example('s = pd.Series([1, 2, 3, 4, 5])\nprint(s * 2)\nprint(s ** 2)\nprint(s + 10)\nprint(s > 3)           # boolean Series\nprint(s[s > 3])        # boolean mask\nprint(s.apply(lambda x: x * x))   # apply any function'),
    DIVIDER,

    section(5, "Index alignment — pandas\' superpower",
        "When two Series interact, pandas **aligns on index** — not on position.  "
        "Missing matches become `NaN`."),
    *example('a = pd.Series([1, 2, 3], index=["x","y","z"])\nb = pd.Series([10, 20, 30], index=["y","z","w"])\nprint(a + b)    # x→NaN, y→22, z→33, w→NaN\n\n# Fill missing values before operating\nprint(a.add(b, fill_value=0))'),
    DIVIDER,

    section(6, "Most-used methods",
        "| Method | Does |\n"
        "|--------|------|\n"
        "| `sum / mean / min / max / std` | aggregation |\n"
        "| `value_counts()` | frequency table |\n"
        "| `sort_values() / sort_index()` | sorting |\n"
        "| `dropna() / fillna(v)` | handle NaN |\n"
        "| `astype(dtype)` | cast |\n"
        "| `unique() / nunique()` | distinct values |\n"
        "| `isin(lst)` | membership mask |\n"
        "| `describe()` | summary statistics |\n"
        "| `cumsum() / cumprod()` | running totals |"),
    *example('s = pd.Series([3,1,4,1,5,9,2,6,5,3], name="nums")\nprint(s.describe())\nprint(s.value_counts())\nprint(s.sort_values(ascending=False))\nprint(s.cumsum())'),

    tricks([
        "`s.value_counts(normalize=True)` gives percentages instead of counts.",
        "`s.map(dict)` replaces values using a lookup dict — faster than `apply` for mapping.",
        "`s.between(low, high)` returns a boolean mask for range checks.",
        "`s.clip(lower, upper)` caps values without a custom `apply`.",
        "`s.str.upper()` — the `str` accessor unlocks string methods on string Series (lesson 10).",
        "`pd.cut(s, bins=5)` discretizes continuous data into bins.",
    ]),

    facts([
        "A pandas `Series` is backed by a **NumPy array** (or Arrow array in pandas 2.x).",
        "`NaN` is a float — adding an int Series to a float produces floats because NaN is float.",
        "Index alignment happens automatically in every arithmetic operation — elegant but surprising at first.",
        "`s.iloc[0]` is always safe; `s[0]` raises if the index is not integer-based in new pandas versions.",
    ]),

    pitfalls([
        "**Index alignment** surprises: `s1 + s2` aligns on index, not position — check your indices!",
        "`s[\"key\"]` is deprecated for position access — always use `.loc` for labels, `.iloc` for positions.",
        "String indices can accidentally shadow integer positions — prefer `.loc`/`.iloc` explicitly.",
        "`NaN != NaN` in Python — use `s.isna()` to detect missing values, never `== np.nan`.",
    ]),

    *practice(
        warmup=[
            "Create a `Series` of monthly sales `[1200, 1500, 900, 1800]` with index `[\"Jan\",\"Feb\",\"Mar\",\"Apr\"]`.",
            "Print the max, min, and mean.",
            "Get the value for `\"Feb\"` using `.loc`.",
        ],
        core=[
            "Filter months where sales > 1100.",
            "Compute cumulative sales (`cumsum`).",
            "Build a grade map: multiply each score by 1.05 (bonus).",
            "Show `value_counts` for `pd.Series([\"A\",\"B\",\"A\",\"C\",\"B\",\"A\"])`.",
        ],
        challenge=[
            "Two Series share a partial index — add them, replace `NaN` with 0.",
            "Given a Series of prices, normalise to 0-1 scale: `(x - min) / (max - min)`.",
            "Use `pd.cut` to bin ages `[22,35,45,18,60,28]` into `Young/Mid/Senior`.",
        ],
    ),
    solutions("""import pandas as pd, numpy as np

sales = pd.Series([1200,1500,900,1800], index=["Jan","Feb","Mar","Apr"])
print(sales.max(), sales.min(), sales.mean())
print(sales.loc["Feb"])

print(sales[sales > 1100])
print(sales.cumsum())

scores = pd.Series([88, 75, 92, 60])
print(scores * 1.05)

print(pd.Series(["A","B","A","C","B","A"]).value_counts())

# Challenge
a = pd.Series([1,2,3], index=["x","y","z"])
b = pd.Series([10,20,30], index=["y","z","w"])
print(a.add(b, fill_value=0))

prices = pd.Series([10, 20, 5, 50, 30])
print((prices - prices.min()) / (prices.max() - prices.min()))

ages = pd.Series([22,35,45,18,60,28])
print(pd.cut(ages, bins=[0,25,45,100], labels=["Young","Mid","Senior"]))
"""),

    quiz([
        ("Difference `.loc` vs `.iloc`?", "`.loc` uses labels; `.iloc` uses integer positions."),
        ("What does index alignment do?", "Lines up values by label before operating — missing labels → NaN."),
        ("How to check for NaN?", "`s.isna()` — never `== np.nan`."),
        ("What does `value_counts()` return?", "A Series of frequencies, sorted descending."),
    ]),

    recap([
        "`Series` = labeled 1-D array with dtype.",
        "Use `.loc[label]` and `.iloc[pos]` — never mix them up.",
        "Operations align on index — fill missing with `.add(fill_value=0)`.",
        "Key methods: `describe`, `value_counts`, `apply`, `map`, `isin`, `dropna`.",
    ]),

    next_lesson("03", "DataFrame"),
])


# =============================================================================
# 03 — DataFrame
# =============================================================================
build_notebook("03_DataFrame.ipynb", [
    banner("03", "DataFrame — the Heart of pandas",
           "2-D labeled table — rows × columns, each column is a Series.",
           learn=[
               "Create DataFrames in every useful way",
               "All essential attributes: `shape`, `dtypes`, `columns`, `index`",
               "Add, rename, drop, and reorder columns",
               "Transpose, copy, and reset the index",
           ],
           prereq=["Series"]),
    DIVIDER,

    section(1, "Creating a DataFrame",
        "Six common ways — you'll see all of them in the wild."),
    *example('import pandas as pd\nimport numpy as np\n\n# 1. From dict of lists\ndf1 = pd.DataFrame({"A":[1,2,3], "B":[4,5,6]})\n\n# 2. From list of dicts (each dict = one row)\ndf2 = pd.DataFrame([{"x":1,"y":2}, {"x":3,"y":4}])\n\n# 3. From NumPy array\ndf3 = pd.DataFrame(np.random.randint(0, 100, (4,3)), columns=["a","b","c"])\n\n# 4. From a CSV (lesson 04 detail)\n# df4 = pd.read_csv("data.csv")\n\n# 5. Expanding a Series\ns = pd.Series([1,2,3], name="vals")\ndf5 = s.to_frame()\n\nfor d in [df1, df2, df3]: print(d, "\\n")'),
    DIVIDER,

    section(2, "Key attributes",
        "| Attribute | Returns |\n"
        "|-----------|--------|\n"
        "| `.shape` | `(rows, cols)` tuple |\n"
        "| `.dtypes` | dtype of each column |\n"
        "| `.columns` | column labels |\n"
        "| `.index` | row labels |\n"
        "| `.values` | underlying NumPy array |\n"
        "| `.size` | total elements |\n"
        "| `.ndim` | always 2 |\n"
        "| `.memory_usage()` | bytes per column |"),
    *example('df = pd.DataFrame({"name":["Alice","Bob","Cara"],"age":[25,30,22],"score":[88.0,92.0,75.0]})\nprint(df.shape)\nprint(df.dtypes)\nprint(df.columns.tolist())\nprint(df.index.tolist())\nprint(df.memory_usage(deep=True))'),
    DIVIDER,

    section(3, "Adding & updating columns",
        "Assignment creates a new column or overwrites it."),
    *example('df = pd.DataFrame({"qty":[10,20,5],"price":[1.5,0.8,3.0]})\n# New column from computation\ndf["revenue"] = df["qty"] * df["price"]\n# New column from a condition\ndf["big_order"] = df["qty"] > 10\n# New constant column\ndf["currency"] = "USD"\n# Using assign (chainable!)\ndf = df.assign(tax=df["revenue"] * 0.1, total=df["revenue"] * 1.1)\nprint(df)'),
    DIVIDER,

    section(4, "Renaming columns",
        "`rename` is the safe, readable way."),
    *example('df = pd.DataFrame({"A":[1,2],"B":[3,4],"c":[5,6]})\n# Rename specific columns\ndf2 = df.rename(columns={"A":"alpha","B":"beta","c":"gamma"})\n\n# Rename all at once\ndf3 = df.copy()\ndf3.columns = ["x","y","z"]\n\n# Lowercase all\ndf4 = df.copy()\ndf4.columns = df4.columns.str.lower()\nprint(df2)'),
    DIVIDER,

    section(5, "Dropping columns and rows",
        "Use `drop` — with `axis=1` for columns, `axis=0` for rows (or `columns=`/`index=` kwargs)."),
    *example('df = pd.DataFrame({"A":[1,2,3],"B":[4,5,6],"C":[7,8,9]})\nprint(df.drop(columns=["C"]))           # drop column\nprint(df.drop(index=[0, 2]))            # drop rows by index\nprint(df.drop(columns=["A","B"]))       # drop multiple'),
    DIVIDER,

    section(6, "Reordering, transposing, resetting index",
        "Common housekeeping operations."),
    *example('df = pd.DataFrame({"name":["Alice","Bob"],"score":[88,92],"age":[25,30]})\n\n# Reorder columns\ndf = df[["name","age","score"]]\n\n# Transpose\nprint(df.T)\n\n# Set a column as index\ndf2 = df.set_index("name")\nprint(df2)\n\n# Reset index back to 0, 1, 2…\nprint(df2.reset_index())'),

    tricks([
        "`df[[\"col1\",\"col2\"]]` selects a subset of columns — note the double brackets.",
        "`df.assign(a=..., b=...)` chains new columns without modifying the original.",
        "`df.copy()` makes a deep copy — avoids the dreaded `SettingWithCopyWarning`.",
        "`df.rename(str.lower, axis=1)` applies a function to every column name.",
        "`df.to_dict(\"records\")` converts to a list-of-dicts — useful for JSON APIs.",
        "`df.pipe(fn)` lets you apply a function to the whole DataFrame — great for method chaining.",
    ]),

    facts([
        "A DataFrame is essentially a **dict of Series** that share the same index.",
        "Each column is a full `Series` object — `df[\"col\"]` gives you that Series.",
        "`df.values` / `df.to_numpy()` returns a 2-D NumPy array — useful for ML libraries.",
        "pandas 2.0 (2023) changed default integer dtype to `Int64` (nullable) in many contexts.",
    ]),

    pitfalls([
        "`df[\"col\"] = value` modifies in place. `df.assign(col=value)` returns a NEW DataFrame.",
        "**Chained indexing** `df[\"A\"][0] = 5` often triggers `SettingWithCopyWarning` — use `df.loc[0,\"A\"] = 5`.",
        "`df.drop(\"col\")` raises — you must pass `axis=1` or `columns=\"col\"` to drop a column.",
        "`df[\"new\"] = series` aligns on index — if indices don't match, you'll get NaN.",
    ]),

    *practice(
        warmup=[
            "Create a `DataFrame` with 5 employees: `name`, `dept`, `salary`.",
            "Print `shape`, `dtypes`, and `columns`.",
            "Add a `bonus` column = 10 % of `salary`.",
        ],
        core=[
            "Rename `salary` → `base_pay` and `bonus` → `extra`.",
            "Drop the `dept` column.",
            "Set `name` as the index, then reset it back.",
            "Reorder columns to `[name, bonus, salary]` order.",
        ],
        challenge=[
            "Use `assign` to add `total_pay = salary + bonus` and `tax = total_pay * 0.2` in one chain.",
            "Convert the DataFrame to a list of dicts (`to_dict`) and back with `pd.DataFrame`.",
            "Transpose the DataFrame and describe what each row now represents.",
        ],
    ),
    solutions("""import pandas as pd

df = pd.DataFrame({"name":["A","B","C","D","E"],
                   "dept":["Eng","HR","Eng","Sales","HR"],
                   "salary":[70000,50000,80000,60000,55000]})
print(df.shape, df.dtypes, df.columns.tolist())

df["bonus"] = df["salary"] * 0.10
df = df.rename(columns={"salary":"base_pay","bonus":"extra"})
df = df.drop(columns=["dept"])
df = df.set_index("name").reset_index()
df = df[["name","extra","base_pay"]]

# Challenge
df2 = df.assign(salary=df["base_pay"],
                total_pay=lambda x: x["base_pay"] + x["extra"],
                tax=lambda x: x["total_pay"] * 0.2)

records = df.to_dict("records")
print(records)
back = pd.DataFrame(records)
print(back)

print(df.T)
"""),

    quiz([
        ("How do you select two columns?", "`df[[\"col1\",\"col2\"]]` — double brackets."),
        ("Safe way to add a new column?", "`df.assign(new=value)` or `df[\"new\"] = value` (both work; `assign` is chainable)."),
        ("How to set a column as the row index?", "`df.set_index(\"col\")`."),
        ("Difference `drop(\"col\")` vs `drop(columns=\"col\")`?", "First form needs `axis=1` or will drop a row. `columns=` is unambiguous."),
    ]),

    recap([
        "DataFrame = dict of Series sharing an index.",
        "Add/update with `df[\"col\"] = ...`; chain with `.assign(...)`.",
        "Rename with `.rename(columns={...})`; drop with `.drop(columns=[...])`.",
        "`.set_index()` / `.reset_index()` swap what serves as row labels.",
    ]),

    next_lesson("04", "Reading and Writing Data"),
])


# =============================================================================
# 04 — Reading & Writing Data
# =============================================================================
build_notebook("04_Reading_and_Writing.ipynb", [
    banner("04", "Reading and Writing Data",
           "One line to load the world — CSV, Excel, JSON, SQL, clipboard.",
           learn=[
               "Read CSV files with the most-used `read_csv` parameters",
               "Read and write Excel, JSON, and SQL",
               "Write DataFrames back to disk",
               "Handle common read errors (encoding, separators, bad rows)",
           ],
           prereq=["DataFrame"]),
    DIVIDER,

    section(1, "CSV — the universal format",
        "`pd.read_csv` has 50+ parameters.  You only need ~10 regularly."),
    *example('import pandas as pd\nimport io\n\n# Simulate a CSV string\ncsv_text = """name,age,score\nAlice,25,88\nBob,30,92\nCara,,75\nDan,35,\n"""\n\ndf = pd.read_csv(io.StringIO(csv_text))\nprint(df)\nprint(df.dtypes)'),
    *example('# Key parameters\ncsv2 = """id;name;salary\n1;Alice;70000\n2;Bob;50000\n3;Cara;80000\n"""\ndf2 = pd.read_csv(io.StringIO(csv2),\n    sep=";",          # delimiter\n    index_col="id",   # column to use as row index\n    dtype={"salary": float},\n    encoding="utf-8",\n)\nprint(df2)\n\n# Save to CSV\ndf2.to_csv("employees.csv")            # with index\ndf2.to_csv("employees_no_idx.csv", index=False)  # without'),
    DIVIDER,

    section(2, "Useful `read_csv` parameters — cheat-sheet",
        "| Parameter | Purpose |\n"
        "|-----------|--------|\n"
        "| `sep` / `delimiter` | column separator (default `,`) |\n"
        "| `header` | row # for column names (default 0) |\n"
        "| `index_col` | column(s) to use as row index |\n"
        "| `usecols` | only load these columns |\n"
        "| `dtype` | dict of forced dtypes |\n"
        "| `nrows` | read only first n rows |\n"
        "| `skiprows` | skip top n rows |\n"
        "| `na_values` | extra strings to treat as NaN |\n"
        "| `parse_dates` | columns to parse as datetime |\n"
        "| `encoding` | file encoding (`utf-8`, `latin-1`, …) |\n"
        "| `chunksize` | iterator over chunks (huge files) |"),
    DIVIDER,

    section(3, "Excel",
        "`pd.read_excel` / `df.to_excel` — requires `openpyxl` (for `.xlsx`) or `xlrd` (`.xls`)."),
    *example('# Write then read back\ndf = pd.DataFrame({"product":["A","B","C"],"sales":[100,200,150]})\ndf.to_excel("sales.xlsx", index=False, sheet_name="Q1")\n\n# Read\nback = pd.read_excel("sales.xlsx", sheet_name="Q1")\nprint(back)\n\n# Multiple sheets\nwith pd.ExcelWriter("multi.xlsx") as w:\n    df.to_excel(w, sheet_name="Sheet1", index=False)\n    df.assign(sales=df["sales"]*2).to_excel(w, sheet_name="Sheet2", index=False)'),
    DIVIDER,

    section(4, "JSON",
        "Four orientations — `records` is the most intuitive."),
    *example('import json\ndf = pd.DataFrame({"x":[1,2,3],"y":[4,5,6]})\n\n# Write\ndf.to_json("data.json", orient="records", indent=2)\n\n# Read\nback = pd.read_json("data.json")\nprint(back)\n\n# Inline — from a Python list-of-dicts\nrecords = [{"a":1,"b":2},{"a":3,"b":4}]\nprint(pd.DataFrame(records))'),
    DIVIDER,

    section(5, "SQL",
        "Read SQL tables directly into a DataFrame.  Works with SQLite, PostgreSQL, MySQL, etc."),
    *example('import sqlite3, pandas as pd\n\n# Create an in-memory SQLite database\nconn = sqlite3.connect(":memory:")\nconn.execute("CREATE TABLE scores (name TEXT, score INT)")\nconn.executemany("INSERT INTO scores VALUES (?,?)",\n                 [("Alice",88),("Bob",92),("Cara",75)])\nconn.commit()\n\n# Read the whole table\ndf = pd.read_sql("SELECT * FROM scores", conn)\nprint(df)\n\n# Write a DataFrame back to SQL\nnew = pd.DataFrame({"name":["Dan"],"score":[95]})\nnew.to_sql("scores", conn, if_exists="append", index=False)\nprint(pd.read_sql("SELECT * FROM scores", conn))'),
    DIVIDER,

    section(6, "Other sources",
        "| Function | Reads |\n"
        "|----------|------|\n"
        "| `read_parquet` | Parquet (fast, column-store) |\n"
        "| `read_feather` | Feather (fast binary) |\n"
        "| `read_clipboard` | paste from clipboard |\n"
        "| `read_html` | HTML tables from a URL |\n"
        "| `read_fwf` | fixed-width text |\n"
        "| `read_xml` | XML data |"),
    *example('# HTML tables — e.g. Wikipedia tables\ntry:\n    tables = pd.read_html("https://en.wikipedia.org/wiki/List_of_countries_by_GDP_(nominal)")\n    print("found", len(tables), "tables")\n    print(tables[2].head())\nexcept Exception as e:\n    print("network error:", e)'),

    tricks([
        "`pd.read_csv(url)` works directly with HTTP URLs — no download needed.",
        "`df.to_csv(sys.stdout, index=False)` prints CSV to screen — great for debugging.",
        "`chunksize=10_000` returns an iterator — process huge files in chunks.",
        "`pd.read_csv(..., usecols=[\"col1\",\"col2\"])` reads only the needed columns — 10× faster for wide files.",
        "`df.to_clipboard()` copies to clipboard — paste into Excel.",
        "Parquet is the modern choice for storing large DataFrames — 5–10× smaller than CSV.",
    ]),

    facts([
        "CSV stands for **Comma-Separated Values** — but separators can be `;`, `\\t`, `|` or anything.",
        "Excel files `>= ~1 M rows` hit the row limit. Use Parquet or CSV for big data.",
        "`pd.read_html` uses `lxml` or `html5lib` to scrape tables — one-line web scraping!",
        "pandas 2.x introduced `pd.read_csv(..., engine=\"pyarrow\")` — dramatically faster parsing.",
    ]),

    pitfalls([
        "Forgetting `index=False` on `to_csv` / `to_excel` writes a phantom 0,1,2 column.",
        "Mixed dtypes in a column (numbers + strings) get silently cast to `object` — check `dtypes`.",
        "CSV with embedded commas in values needs quoting — most CSVs handle this, but check.",
        "`read_excel` is slow for large files — export to CSV if speed matters.",
    ]),

    *practice(
        warmup=[
            "Create a DataFrame and save it to `people.csv` (no index).",
            "Read it back and verify it looks the same.",
            "Read a CSV and print only the first 5 rows and 3 columns.",
        ],
        core=[
            "Read a semicolon-delimited CSV string and show `shape` and `dtypes`.",
            "Save a DataFrame to an Excel file and open two different sheets.",
            "Read a CSV but skip the first 2 rows and load only 3 columns.",
            "Write and read back a JSON in `records` orientation.",
        ],
        challenge=[
            "Read a large CSV in chunks of 1000 rows; compute the running sum of a numeric column.",
            "Scrape the first HTML table from a Wikipedia page using `pd.read_html`.",
            "Create an SQLite database, insert a DataFrame, query it back with a `WHERE` clause.",
        ],
    ),
    solutions("""import pandas as pd, io, sqlite3

# Warm-up
df = pd.DataFrame({"name":["Alice","Bob"],"age":[25,30],"city":["Paris","Tokyo"]})
df.to_csv("people.csv", index=False)
print(pd.read_csv("people.csv"))
print(pd.read_csv("people.csv").head())

# Core
csv_s = "a;b;c\\n1;2;3\\n4;5;6"
d = pd.read_csv(io.StringIO(csv_s), sep=";")
print(d.shape, d.dtypes)

df.to_excel("people.xlsx", sheet_name="Sheet1", index=False)
with pd.ExcelWriter("multi.xlsx") as w:
    df.to_excel(w, "Alpha", index=False)
    df.to_excel(w, "Beta", index=False)

csv_skip = "junk\\njunk\\nname,score\\nAlice,88\\nBob,92\\n"
print(pd.read_csv(io.StringIO(csv_skip), skiprows=2, usecols=["name","score"]))

df.to_json("p.json", orient="records", indent=2)
print(pd.read_json("p.json"))

# Challenge — chunks
big = pd.DataFrame({"v":range(5000)})
big.to_csv("big.csv", index=False)
total = 0
for chunk in pd.read_csv("big.csv", chunksize=1000):
    total += chunk["v"].sum()
print("sum:", total)

conn = sqlite3.connect(":memory:")
df.to_sql("people", conn, index=False)
print(pd.read_sql("SELECT * FROM people WHERE age > 25", conn))
"""),

    quiz([
        ("How to skip the CSV row-index when saving?", "`df.to_csv(\"f.csv\", index=False)`."),
        ("Which engine is fastest for reading CSV in pandas 2?", "pyarrow — use `engine=\"pyarrow\"`."),
        ("What `orient` for JSON list-of-dicts?", "`orient=\"records\"`."),
        ("How to read only some columns from CSV?", "`usecols=[\"col1\",\"col2\"]`."),
    ]),

    recap([
        "`read_csv` is the workhorse — master `sep`, `index_col`, `usecols`, `parse_dates`, `chunksize`.",
        "Always `index=False` when writing unless the index is meaningful.",
        "Parquet > CSV for storing large data on disk.",
        "SQL round-trips: `read_sql` reads, `to_sql` writes.",
    ]),

    next_lesson("05", "Viewing and Inspecting"),
])


# =============================================================================
# 05 — Viewing & Inspecting
# =============================================================================
build_notebook("05_Viewing_and_Inspecting.ipynb", [
    banner("05", "Viewing and Inspecting Data",
           "The first thing you do with every new dataset.",
           learn=[
               "Quick-look methods: `head`, `tail`, `sample`, `info`, `describe`",
               "Counting, unique values, and frequency tables",
               "Detecting missing data",
               "Styling DataFrames for clear presentation",
           ],
           prereq=["DataFrame", "reading data"]),
    DIVIDER,

    section(1, "First look — the EDA checklist",
        "Every time you load a new dataset, run through this checklist."),
    *example('import pandas as pd\nimport numpy as np\n\n# Build a realistic demo dataset\nnp.random.seed(42)\ndf = pd.DataFrame({\n    "id":    range(1, 11),\n    "name":  [f"Person_{i}" for i in range(10)],\n    "age":   [25,30,22,35,28,None,41,33,26,29],\n    "dept":  ["Eng","HR","Eng","Sales","HR","Eng","Sales","HR","Eng","Sales"],\n    "salary":[70000,50000,80000,60000,55000,72000,None,52000,78000,63000],\n    "score": np.random.uniform(60,100,10).round(1),\n})\n\nprint("--- head ---");     print(df.head())\nprint("--- tail ---");     print(df.tail(3))\nprint("--- sample ---");   print(df.sample(3, random_state=1))\nprint("--- shape ---");    print(df.shape)'),
    DIVIDER,

    section(2, "`info()` — the most important one-liner",
        "Shows column names, dtypes, non-null counts, and memory usage."),
    *example('df.info()\ndf.info(memory_usage="deep")   # true memory including strings'),
    DIVIDER,

    section(3, "`describe()` — summary statistics",
        "Numeric columns by default; pass `include=\"all\"` for every column."),
    *example('print(df.describe())\nprint(df.describe(include="all"))    # adds freq, top for categoricals\nprint(df[["age","salary"]].describe().round(1))'),
    DIVIDER,

    section(4, "Counting & unique values",
        "Know your data's cardinality before you transform it."),
    *example('print("nunique per column:"); print(df.nunique())\nprint("dept counts:");       print(df["dept"].value_counts())\nprint("dept %:");             print(df["dept"].value_counts(normalize=True).mul(100).round(1))\nprint("unique values:");      print(df["dept"].unique())'),
    DIVIDER,

    section(5, "Detecting missing data",
        "Two patterns: per-cell booleans and column/row summaries."),
    *example('print(df.isna())              # boolean DataFrame\nprint(df.isna().sum())        # NaN count per column\nprint(df.isna().sum() / len(df) * 100)   # % missing\nprint(df.notna().all())       # columns with NO missing\nprint(df[df.isna().any(axis=1)])   # rows with ANY missing'),
    DIVIDER,

    section(6, "Quick column profiling",
        "A mini one-liner EDA pattern."),
    *example('def profile(df):\n    return pd.DataFrame({\n        "dtype":    df.dtypes,\n        "non_null": df.notna().sum(),\n        "nulls":    df.isna().sum(),\n        "unique":   df.nunique(),\n        "min":      df.min(numeric_only=True),\n        "max":      df.max(numeric_only=True),\n        "mean":     df.mean(numeric_only=True),\n    })\nprint(profile(df))'),
    DIVIDER,

    section(7, "Styling for presentation",
        "pandas\' `Styler` highlights patterns in Jupyter."),
    *example('# Highlight highest salary, gradient on score\n(\n    df[["name","dept","salary","score"]]\n    .style\n    .highlight_max(subset=["salary"], color="lightgreen")\n    .highlight_min(subset=["salary"], color="salmon")\n    .background_gradient(subset=["score"], cmap="YlOrRd")\n    .format({"salary": "${:,.0f}", "score": "{:.1f}"})\n)'),

    tricks([
        "`df.head(10).T` — transpose for wide DataFrames (columns → rows).",
        "`df.memory_usage(deep=True).sum() / 1024**2` — MB used.",
        "`df.describe(percentiles=[.1,.25,.5,.75,.9])` — custom percentiles.",
        "`df.dtypes.value_counts()` — quick summary of dtype distribution.",
        "`pd.set_option(\"display.max_rows\", 100)` — show more rows in Jupyter.",
        "`df.select_dtypes(include=\"number\")` — numeric columns only.",
    ]),

    facts([
        "`df.info()` is usually the very first thing data scientists run on a new dataset.",
        "`.describe()` was inspired by R\'s `summary()` function.",
        "The `Styler` API renders as HTML in Jupyter — it doesn\'t change the underlying data.",
        "Missing data in pandas is represented as `NaN` (float) or `pd.NA` (in newer nullable dtypes).",
    ]),

    pitfalls([
        "`df.describe()` skips non-numeric columns by default — use `include=\"all\"` for the full picture.",
        "`df.count()` returns NON-null counts — easily confused with `len(df)` which counts all rows.",
        "An object column that looks numeric might be string — check `dtypes`!",
        "`df.isna()` and `df.isnull()` are identical — choose one and be consistent.",
    ]),

    *practice(
        warmup=[
            "On any DataFrame: print `head(3)`, `tail(2)`, `shape`, `dtypes`.",
            "Print the null count per column.",
            "Print unique values in a categorical column.",
        ],
        core=[
            "Find all rows that have at least one missing value.",
            "Print `value_counts(normalize=True)` for a categorical column as percentage.",
            "Use `describe(include=\"all\")` and explain what `top` and `freq` mean for strings.",
            "Build the `profile(df)` function from the example above on your own DataFrame.",
        ],
        challenge=[
            "Load the Titanic CSV from a URL and: count missing per column, show % missing, identify columns with > 20 % missing.",
            "Apply `style.background_gradient` to a salary column and `format` it as `$N,NNN`.",
            "Write a function `eda(df)` that prints shape, dtypes, missing%, describe — a one-call EDA report.",
        ],
    ),
    solutions("""import pandas as pd, numpy as np

df = pd.DataFrame({"A":[1,None,3],"B":["x","y",None],"C":[10,20,30]})
print(df.head(3), df.tail(2), df.shape, df.dtypes)
print(df.isna().sum())
print(df["B"].unique())

print(df[df.isna().any(axis=1)])
vc = df["B"].value_counts(normalize=True) * 100
print(vc.round(1).astype(str) + "%")

# profile
def profile(df):
    return pd.DataFrame({"dtype":df.dtypes,"nulls":df.isna().sum(),"unique":df.nunique()})
print(profile(df))

# Challenge
url = "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/titanic.csv"
t = pd.read_csv(url)
miss = t.isna().sum()
print(miss[miss > 0])
print((miss / len(t) * 100).round(1)[miss > 0])
print(miss[miss / len(t) > 0.2].index.tolist())

# eda helper
def eda(df):
    print("Shape:", df.shape)
    print("Dtypes:\\n", df.dtypes)
    pct = df.isna().sum() / len(df) * 100
    print("Missing%:\\n", pct[pct > 0].round(1))
    print("Describe:\\n", df.describe(include="all"))
eda(t)
"""),

    quiz([
        ("What does `df.info()` show?", "Column names, dtypes, non-null counts, memory."),
        ("`df.count()` vs `len(df)`?", "`count()` = non-null per column; `len` = total rows."),
        ("How to find rows with any NaN?", "`df[df.isna().any(axis=1)]`."),
        ("How to see describe for string columns?", "`df.describe(include=\"all\")`."),
    ]),

    recap([
        "EDA checklist: `head`, `info`, `describe`, `isna().sum()`, `value_counts`.",
        "`info()` shows dtypes + missing counts in one line.",
        "`describe(include=\"all\")` profiles every column.",
        "Style with `.style.background_gradient` for quick visual scanning.",
    ]),

    next_lesson("06", "Selecting and Indexing"),
])


print("\nPandas Part 1a (lessons 00-05) built in", ROOT.resolve())
