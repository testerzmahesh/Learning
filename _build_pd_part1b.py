"""Pandas notebooks Part 1b — lessons 06-07."""
from _pd_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, ROOT,
)

# =============================================================================
# 06 — Selecting & Indexing
# =============================================================================
build_notebook("06_Selecting_and_Indexing.ipynb", [
    banner("06", "Selecting and Indexing",
           "loc, iloc, boolean masks — choosing exactly the data you need.",
           learn=[
               "Column selection: single, multiple, `filter`",
               "Row selection: `.loc` (label), `.iloc` (position)",
               "Boolean masking and compound conditions",
               "The `query()` method for readable filters",
           ],
           prereq=["DataFrame", "viewing & inspecting"]),
    DIVIDER,

    section(1, "Column selection",
        "Three flavours — know all three."),
    *example('import pandas as pd\nimport numpy as np\n\ndf = pd.DataFrame({\n    "name":   ["Alice","Bob","Cara","Dan","Eve"],\n    "age":    [25, 30, 22, 35, 28],\n    "dept":   ["Eng","HR","Eng","Sales","HR"],\n    "salary": [70000, 50000, 80000, 60000, 55000],\n    "score":  [88.5, 72.0, 91.0, 66.5, 84.0],\n})\n\nprint(df["name"])              # Series\nprint(df[["name","salary"]])   # DataFrame (double-brackets)\nprint(df.salary)               # dot notation (only for valid identifiers)'),
    DIVIDER,

    section(2, "`.loc` — label-based selection",
        "Row labels and column names. Slices are **inclusive** on both ends."),
    *example('df2 = df.set_index("name")\n\nprint(df2.loc["Alice"])               # single row → Series\nprint(df2.loc["Alice":"Cara"])        # row slice\nprint(df2.loc["Alice","salary"])      # single cell\nprint(df2.loc["Alice":"Dan", "age":"salary"])  # rows + columns slice'),
    DIVIDER,

    section(3, "`.iloc` — position-based selection",
        "Integer positions 0..n-1. Slices are exclusive on the end (like Python lists)."),
    *example('print(df.iloc[0])              # first row\nprint(df.iloc[-1])             # last row\nprint(df.iloc[0:3])            # rows 0,1,2\nprint(df.iloc[0, 2])           # cell at row0, col2\nprint(df.iloc[:, [0, 3]])      # all rows, cols 0 and 3\nprint(df.iloc[[0,2,4], :3])   # rows 0,2,4; cols 0-2'),
    DIVIDER,

    section(4, "Boolean masking",
        "Create a True/False Series, then use it to filter rows."),
    *example('# Single condition\nprint(df[df["age"] > 27])\n\n# Compound — & and | (wrap each condition in parentheses!)\nprint(df[(df["dept"] == "Eng") & (df["score"] >= 88)])\nprint(df[(df["dept"] == "HR") | (df["salary"] > 70000)])\n\n# Negation\nprint(df[~(df["dept"] == "HR")])\n\n# isin — multiple values\nprint(df[df["dept"].isin(["Eng","Sales"])])'),
    DIVIDER,

    section(5, "`query()` — readable filters",
        "SQL-style string — cleaner for complex conditions."),
    *example('print(df.query("age > 27"))\nprint(df.query("dept == \'Eng\' and score >= 88"))\nprint(df.query("salary.between(55000, 72000)"))\n\n# Use a variable with @\nmin_salary = 60000\nprint(df.query("salary >= @min_salary"))\n\n# Combine with method chains\nresult = (\n    df.query("dept != \'HR\'")\n    .query("score > 80")\n    .sort_values("salary", ascending=False)\n)\nprint(result)'),
    DIVIDER,

    section(6, "`filter()` — select columns or rows by pattern",
        "`DataFrame.filter` operates on **labels** (column or index) not values."),
    *example('# Columns matching a pattern\nprint(df.filter(like="s"))          # columns containing "s"\nprint(df.filter(regex="^(name|age)"))  # regex on column names\nprint(df.filter(items=["name","score"]))  # exact list'),

    tricks([
        "`df.loc[df[\"col\"].between(a, b)]` is cleaner than `& |` for range checks.",
        "`df.nlargest(5, \"salary\")` and `df.nsmallest` avoid explicit sort+head.",
        "`df.loc[:, \"age\":\"score\"]` slices columns by label range.",
        "`df.where(mask)` keeps matching values and fills rest with NaN — inverse of boolean mask.",
        "`df.mask(mask)` fills matching values with NaN — opposite of `where`.",
        "String `query` is compiled once — use it inside loops, it\'s fast.",
    ]),

    facts([
        "`loc` stands for **loc**ation by label; `iloc` for **i**nteger location.",
        "Boolean masks work because comparing a Series returns a new boolean Series, which pandas uses to filter row-by-row at C speed.",
        "`query` was inspired by R\'s `dplyr::filter` and SQL WHERE — speeds up interactive analysis.",
        "pandas row selection `df[2:5]` (slice) is positional; `df[\"a\"]` (single key) is column — yes, it\'s confusing.",
    ]),

    pitfalls([
        "**Chain indexing** `df[\"col\"][0]` — never do this; always `df.loc[0,\"col\"]`.",
        "In boolean masks, use `&` / `|` NOT `and` / `or` — Python\'s `and`/`or` don\'t work element-wise.",
        "`.loc` with a label slice includes BOTH endpoints; `.iloc` excludes the end — classic source of off-by-one bugs.",
        "`df.iloc[0]` returns a Series — to get a single value, use `df.iloc[0, col_idx]` or `df.iat[0, col_idx]`.",
    ]),

    *practice(
        warmup=[
            "Select only the `name` and `score` columns.",
            "Select rows where `age > 28`.",
            "Use `.iloc` to get the last 2 rows.",
        ],
        core=[
            "Use `.loc` to get rows for `\"Bob\"` and `\"Cara\"` (after setting `name` as index).",
            "Boolean mask: engineers with score ≥ 90.",
            "Use `query` to find people earning between 55 000 and 75 000.",
            "Use `isin` to select rows where dept is either `HR` or `Sales`.",
        ],
        challenge=[
            "Use `df.where(mask)` to zero-out scores below 80 (replace with NaN).",
            "Select every other row using `.iloc` step slicing.",
            "Chain `filter`, `query`, and `sort_values` to get the top-3 Eng employees by score.",
        ],
    ),
    solutions("""import pandas as pd

df = pd.DataFrame({"name":["Alice","Bob","Cara","Dan","Eve"],
                   "age":[25,30,22,35,28],
                   "dept":["Eng","HR","Eng","Sales","HR"],
                   "salary":[70000,50000,80000,60000,55000],
                   "score":[88.5,72.0,91.0,66.5,84.0]})

print(df[["name","score"]])
print(df[df["age"] > 28])
print(df.iloc[-2:])

df2 = df.set_index("name")
print(df2.loc[["Bob","Cara"]])

print(df[(df["dept"]=="Eng") & (df["score"] >= 90)])
print(df.query("salary.between(55000,75000)"))
print(df[df["dept"].isin(["HR","Sales"])])

# Challenge
print(df.where(df["score"] >= 80))
print(df.iloc[::2])
result = (df.filter(items=["name","dept","score"])
           .query("dept == 'Eng'")
           .sort_values("score", ascending=False)
           .head(3))
print(result)
"""),

    quiz([
        ("Difference between `loc` and `iloc`?", "`loc` uses labels (inclusive slice); `iloc` uses positions (exclusive end)."),
        ("Why use `&` not `and` in masks?", "`and` is Python's scalar operator — doesn't broadcast; `&` is element-wise."),
        ("How to select rows matching any of a list of values?", "`df[df[\"col\"].isin([v1,v2,v3])]`."),
        ("Fastest readable filter syntax?", "`df.query(\"condition\")` — string-based, chainable."),
    ]),

    recap([
        "`.loc[rows, cols]` — labels; slices inclusive.",
        "`.iloc[rows, cols]` — integers; slices exclusive end.",
        "Boolean mask: `df[condition]` — use `&`, `|`, `~`.",
        "`query(\"str\")` is clean and chainable; use `@var` for Python variables.",
    ]),

    next_lesson("07", "Filtering and Sorting"),
])


# =============================================================================
# 07 — Filtering & Sorting
# =============================================================================
build_notebook("07_Filtering_and_Sorting.ipynb", [
    banner("07", "Filtering and Sorting",
           "Narrow your data down and put it in order.",
           learn=[
               "Sort by one or multiple columns with `sort_values`",
               "Sort by index with `sort_index`",
               "`nlargest` / `nsmallest` — top-N without sorting all rows",
               "Advanced filter patterns: `between`, string contains, date ranges",
           ],
           prereq=["selecting & indexing"]),
    DIVIDER,

    section(1, "`sort_values` — sort by column(s)",
        "The workhorse for ordering rows."),
    *example('import pandas as pd\nimport numpy as np\n\ndf = pd.DataFrame({\n    "name":   ["Alice","Bob","Cara","Dan","Eve","Frank"],\n    "dept":   ["Eng","HR","Eng","Sales","HR","Eng"],\n    "salary": [70000,50000,80000,60000,55000,72000],\n    "score":  [88.5, 72.0, 91.0, 66.5, 84.0, 79.5],\n    "joined": pd.to_datetime(["2020-01","2019-06","2021-03","2018-11","2020-08","2022-01"]),\n})\n\n# Single column\nprint(df.sort_values("salary"))\n\n# Multiple columns (primary + secondary sort)\nprint(df.sort_values(["dept","salary"], ascending=[True, False]))\n\n# Ignore original index in output\nprint(df.sort_values("score", ascending=False, ignore_index=True))'),
    DIVIDER,

    section(2, "`sort_index` — sort by row labels",
        "Useful after `groupby`, `merge`, or other operations that shuffle the index."),
    *example('shuffled = df.sample(frac=1, random_state=1)\nprint(shuffled.sort_index())         # restore original order\n\n# Sort descending on index\nprint(df.sort_index(ascending=False))'),
    DIVIDER,

    section(3, "`nlargest` / `nsmallest`",
        "Much faster than sort + head for large DataFrames."),
    *example('print(df.nlargest(3, "salary"))\nprint(df.nsmallest(2, "score"))\n\n# keep="all" keeps ties\nprint(df.nlargest(3, "salary", keep="all"))'),
    DIVIDER,

    section(4, "Advanced filter patterns",
        "Common real-world filtering recipes."),
    *example('# Between (inclusive)\nprint(df[df["salary"].between(55000, 72000)])\n\n# String contains (case-insensitive)\nprint(df[df["name"].str.contains("a", case=False)])\n\n# Date range\nstart, end = pd.Timestamp("2020-01-01"), pd.Timestamp("2021-12-31")\nprint(df[df["joined"].between(start, end)])\n\n# Multiple isin\nprint(df[df["dept"].isin(["Eng","Sales"])])\n\n# NOT in — use ~\nprint(df[~df["dept"].isin(["HR"])])'),
    DIVIDER,

    section(5, "Combining sort + filter in a chain",
        "Method chaining reads like English — hard to write bad code this way."),
    *example('result = (\n    df\n    .query("dept in [\'Eng\',\'Sales\']")\n    .loc[lambda d: d["score"] >= 75]\n    .sort_values(["dept","score"], ascending=[True, False])\n    .reset_index(drop=True)\n)\nprint(result)'),
    DIVIDER,

    section(6, "Rank — ordinal position within a group",
        "`rank()` assigns a rank number without sorting the DataFrame."),
    *example('df["salary_rank"] = df["salary"].rank(ascending=False, method="dense").astype(int)\ndf["score_rank"]  = df["score"].rank(ascending=False, method="min").astype(int)\nprint(df[["name","salary","salary_rank","score","score_rank"]])'),

    tricks([
        "`sort_values(na_position=\"first\")` puts NaN at the top instead of the end.",
        "`df.sort_values(\"col\", key=lambda s: s.str.lower())` sorts case-insensitively.",
        "Method `rank(pct=True)` gives percentile ranks (0–1) — useful for percentile normalization.",
        "`rank(method=\"first\")` breaks ties by order of appearance.",
        "After sorting, call `.reset_index(drop=True)` to get clean 0..n-1 index.",
    ]),

    facts([
        "`sort_values` uses a **stable** merge sort by default — equal values keep their original order.",
        "`nlargest`/`nsmallest` use a partial sort (heapq internally) — O(n log k) vs O(n log n) for full sort.",
        "pandas `rank` mirrors SQL `RANK()`, `DENSE_RANK()`, `ROW_NUMBER()` via the `method` parameter.",
    ]),

    pitfalls([
        "`sort_values` returns a **new** DataFrame by default — assign it back: `df = df.sort_values(...)` or use `inplace=True` (not recommended in chains).",
        "Forgetting `ascending=False` when you want descending — the default is ascending.",
        "`nlargest` / `nsmallest` do NOT reset the index — apply `.reset_index(drop=True)` if needed.",
        "Sorting on an object-dtype column containing mixed types (int + str) raises in Python 3.",
    ]),

    *practice(
        warmup=[
            "Sort the employees DataFrame by `salary` descending.",
            "Get the top-2 scorers with `nlargest`.",
            "Sort by `dept` ascending then `salary` descending.",
        ],
        core=[
            "Filter salaries between 55 000 and 75 000, then sort descending.",
            "Find all employees whose name contains the letter `a` (case-insensitive).",
            "Add a `rank` column (dense rank on salary, descending).",
            "Chain: filter dept='Eng', sort by score desc, reset index.",
        ],
        challenge=[
            "Group by dept, then within each group sort by score descending — produce a single sorted DataFrame.",
            "Find the top-3 scorers per department using `groupby` + `nlargest`.",
            "Sort a DataFrame by a column of strings in a **custom order** (e.g., Eng < HR < Sales) using `pd.Categorical`.",
        ],
    ),
    solutions("""import pandas as pd

df = pd.DataFrame({"name":["Alice","Bob","Cara","Dan","Eve","Frank"],
                   "dept":["Eng","HR","Eng","Sales","HR","Eng"],
                   "salary":[70000,50000,80000,60000,55000,72000],
                   "score":[88.5,72.0,91.0,66.5,84.0,79.5]})

print(df.sort_values("salary", ascending=False))
print(df.nlargest(2, "score"))
print(df.sort_values(["dept","salary"], ascending=[True,False]))

print(df[df["salary"].between(55000,75000)].sort_values("salary", ascending=False))
print(df[df["name"].str.contains("a", case=False)])

df["rank"] = df["salary"].rank(ascending=False, method="dense").astype(int)
print(df[["name","salary","rank"]])

result = (df.query("dept=='Eng'")
           .sort_values("score", ascending=False)
           .reset_index(drop=True))
print(result)

# Challenge
sorted_df = df.sort_values(["dept","score"], ascending=[True,False]).reset_index(drop=True)
print(sorted_df)

top3_dept = df.groupby("dept", group_keys=False).apply(lambda g: g.nlargest(1,"score"))
print(top3_dept)

cat_order = pd.CategoricalDtype(["Eng","HR","Sales"], ordered=True)
df["dept_cat"] = df["dept"].astype(cat_order)
print(df.sort_values("dept_cat"))
"""),

    quiz([
        ("How to sort by two columns?", "`df.sort_values([\"col1\",\"col2\"], ascending=[True,False])`."),
        ("Faster than `sort_values + head` for top-N?", "`df.nlargest(n, \"col\")`."),
        ("What does `rank(method='dense')` do?", "No gaps in rank numbers — ties get the same rank, next rank is consecutive."),
        ("How to sort ascending by string ignoring case?", "`df.sort_values(\"col\", key=lambda s: s.str.lower())`."),
    ]),

    recap([
        "`sort_values([cols], ascending=[...])` — multi-column sort.",
        "`nlargest(n, col)` / `nsmallest(n, col)` — O(n log k) fast top-N.",
        "Boolean masks + `between`, `isin`, `str.contains` — real-world filter patterns.",
        "Chain: `query → filter → sort → reset_index` for clean readable pipelines.",
    ]),

    next_lesson("08", "Handling Missing Data"),
])

print("\nPandas Part 1b (lessons 06-07) built in", ROOT.resolve())
