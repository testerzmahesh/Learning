"""Pandas notebooks Part 2b — lessons 13-14 (groupby, merge)."""
from _pd_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, ROOT,
)

# =============================================================================
# 13 — GroupBy & Aggregation
# =============================================================================
build_notebook("13_GroupBy.ipynb", [
    banner("13", "GroupBy and Aggregation",
           "Split your data, apply a function, combine the results.",
           learn=[
               "The split-apply-combine pattern",
               "Multiple aggregations with `agg`",
               "`transform` — group-aware column creation",
               "`filter` — keep groups that meet a condition",
               "Named aggregation — clean, readable output",
           ],
           prereq=["DataFrame", "filtering & sorting"]),
    DIVIDER,

    section(1, "The split-apply-combine pattern",
        "1. **Split** the DataFrame into groups  \n"
        "2. **Apply** a function to each group  \n"
        "3. **Combine** the results into a new structure"),
    *example('import pandas as pd\nimport numpy as np\n\ndf = pd.DataFrame({\n    "dept":   ["Eng","HR","Eng","Sales","HR","Eng","Sales","HR"],\n    "name":   ["Alice","Bob","Cara","Dan","Eve","Frank","Grace","Hank"],\n    "salary": [70000,50000,80000,60000,55000,72000,62000,53000],\n    "score":  [88, 72, 91, 66, 84, 79, 74, 68],\n})\n\nprint(df.groupby("dept")["salary"].mean())\nprint(df.groupby("dept")["salary"].sum())\nprint(df.groupby("dept").size())   # count per group'),
    DIVIDER,

    section(2, "`agg` — multiple aggregations at once",
        "Pass a list of functions, or a dict mapping column → function(s)."),
    *example('# List of functions\nprint(df.groupby("dept")["salary"].agg(["mean","min","max","count"]))\n\n# Dict mapping\nprint(df.groupby("dept").agg({\n    "salary": ["mean","max"],\n    "score":  ["mean","min"],\n}))'),
    DIVIDER,

    section(3, "Named aggregation (pandas 0.25+)",
        "Cleaner output — name each metric explicitly."),
    *example('result = df.groupby("dept").agg(\n    avg_salary = ("salary", "mean"),\n    max_salary = ("salary", "max"),\n    avg_score  = ("score",  "mean"),\n    head_count = ("name",   "count"),\n)\nprint(result.round(1))'),
    DIVIDER,

    section(4, "`transform` — broadcast group stats back to original shape",
        "Returns a Series/DataFrame of the **same length** as the original — great for adding group-level features."),
    *example('df["dept_avg_salary"] = df.groupby("dept")["salary"].transform("mean")\ndf["salary_vs_avg"]   = df["salary"] - df["dept_avg_salary"]\ndf["dept_rank"]       = df.groupby("dept")["score"].rank(ascending=False, method="dense")\nprint(df[["name","dept","salary","dept_avg_salary","salary_vs_avg","dept_rank"]])'),
    DIVIDER,

    section(5, "`filter` — keep/drop entire groups",
        "Keep only groups where a condition (applied to the group) returns True."),
    *example('# Keep only departments with at least 3 people\nprint(df.groupby("dept").filter(lambda g: len(g) >= 3))\n\n# Keep depts where average salary > 60000\nprint(df.groupby("dept").filter(lambda g: g["salary"].mean() > 60000))'),
    DIVIDER,

    section(6, "Iterating over groups",
        "Sometimes you need to loop — but exhaust vectorised options first."),
    *example('for dept_name, group_df in df.groupby("dept"):\n    print(f"--- {dept_name} ---")\n    print(group_df[["name","salary"]].to_string(index=False))'),
    DIVIDER,

    section(7, "Custom aggregation functions",
        "Pass any callable — it receives the group as a Series/DataFrame."),
    *example('def range_iqr(s):\n    return s.quantile(0.75) - s.quantile(0.25)\n\nprint(df.groupby("dept")["salary"].agg(range_iqr))\nprint(df.groupby("dept")["salary"].agg(lambda s: s.max() / s.min()))'),

    tricks([
        "`groupby(dropna=False)` includes NaN as its own group — useful for auditing.",
        "`groupby([\"dept\",\"year\"])` multi-column groupby gives a hierarchical result.",
        "`groupby().ngroups` — how many groups exist.",
        "`groupby().get_group('Eng')` — extract a single group as a DataFrame.",
        "`groupby().cumsum()` / `.cummax()` — running group aggregations.",
        "`as_index=False` returns a flat DataFrame without the group column as index.",
    ]),

    facts([
        "GroupBy is modeled on SQL `GROUP BY` and Hadley Wickham's split-apply-combine framework (2011).",
        "`transform` is the key to **feature engineering** — adding group statistics as new features for ML.",
        "A `GroupBy` object is lazy — it does nothing until you call `.agg()`, `.transform()`, etc.",
        "pandas GroupBy internally sorts group keys — use `sort=False` for a small speed boost.",
    ]),

    pitfalls([
        "`groupby().apply()` can be slow — prefer `agg`/`transform` when possible.",
        "After `agg`, column names become a `MultiIndex` — use `named agg` to avoid that.",
        "`groupby().mean()` silently drops non-numeric columns — use `numeric_only=True` explicitly.",
        "Forgetting `as_index=False` when you want the group column in the result, not as the index.",
    ]),

    *practice(
        warmup=[
            "Group by `dept` and compute average salary.",
            "Group by `dept` and count how many people are in each.",
            "Use named aggregation to get `min_salary`, `max_salary`, `count`.",
        ],
        core=[
            "Add a `dept_avg` column using `transform` — without losing original rows.",
            "Compute each person's salary relative to their department average.",
            "Filter: keep only departments with average score > 75.",
            "Group by `dept`, sort each group by score descending, take the top employee per group.",
        ],
        challenge=[
            "Build a department report: avg_salary, salary_stddev, top_scorer (name), head_count — all in one `agg` call.",
            "Use `transform('rank')` to rank employees within their department by salary.",
            "Compute the running cumulative salary total per department (`groupby().cumsum()`).",
        ],
    ),
    solutions("""import pandas as pd, numpy as np

df = pd.DataFrame({"dept":["Eng","HR","Eng","Sales","HR","Eng","Sales","HR"],
                   "name":["Alice","Bob","Cara","Dan","Eve","Frank","Grace","Hank"],
                   "salary":[70000,50000,80000,60000,55000,72000,62000,53000],
                   "score":[88,72,91,66,84,79,74,68]})

print(df.groupby("dept")["salary"].mean())
print(df.groupby("dept").size())

rpt = df.groupby("dept").agg(
    min_salary=("salary","min"),
    max_salary=("salary","max"),
    count=("name","count"))
print(rpt)

df["dept_avg"] = df.groupby("dept")["salary"].transform("mean")
df["rel_salary"] = df["salary"] - df["dept_avg"]
print(df[["name","dept","salary","dept_avg","rel_salary"]])

print(df.groupby("dept").filter(lambda g: g["score"].mean() > 75))

top = df.sort_values("score",ascending=False).groupby("dept").first()
print(top[["name","score"]])

# Challenge
report = df.groupby("dept").agg(
    avg_salary=("salary","mean"),
    salary_std=("salary","std"),
    head_count=("name","count"))
print(report.round(1))

df["dept_salary_rank"] = df.groupby("dept")["salary"].rank(ascending=False,method="dense").astype(int)
print(df[["name","dept","salary","dept_salary_rank"]])

df_sorted = df.sort_values(["dept","name"])
df_sorted["cum_salary"] = df_sorted.groupby("dept")["salary"].cumsum()
print(df_sorted[["dept","name","salary","cum_salary"]])
"""),

    quiz([
        ("What does `transform` return vs `agg`?", "`transform` returns a Series of the same length as the input; `agg` returns one row per group."),
        ("How to include NaN as a group key?", "`groupby(col, dropna=False)`."),
        ("Named aggregation syntax?", "`df.groupby('g').agg(new_name=('col', 'func'))`."),
        ("GroupBy is lazy — what does that mean?", "No computation until you call `.agg()`, `.transform()`, etc."),
    ]),

    recap([
        "`groupby(col).agg(...)` — split-apply-combine in one line.",
        "Named aggregation: `agg(label=(col, func))` for clean column names.",
        "`transform` broadcasts group stats back — same shape as input.",
        "`filter(lambda g: ...)` keeps/removes whole groups.",
    ]),

    next_lesson("14", "Merging Joining and Concatenating"),
])


# =============================================================================
# 14 — Merging, Joining & Concatenating
# =============================================================================
build_notebook("14_Merging_Joining.ipynb", [
    banner("14", "Merging, Joining and Concatenating",
           "Combine DataFrames like SQL — INNER, LEFT, RIGHT, OUTER, and more.",
           learn=[
               "`pd.concat` — stack DataFrames vertically or horizontally",
               "`pd.merge` — SQL-style joins on one or more keys",
               "`.join` — merge on index",
               "All join types: inner, left, right, outer, cross",
               "Diagnosing merge issues: duplicates, mismatched keys, indicator",
           ],
           prereq=["DataFrame", "groupby"]),
    DIVIDER,

    section(1, "`pd.concat` — stacking DataFrames",
        "Rows (default) or columns — the simplest combine operation."),
    *example('import pandas as pd\nimport numpy as np\n\ndf1 = pd.DataFrame({"name":["Alice","Bob"],"score":[88,92]})\ndf2 = pd.DataFrame({"name":["Cara","Dan"],"score":[75,91]})\ndf3 = pd.DataFrame({"name":["Eve"],"score":[84],"city":["Paris"]})\n\n# Vertical stack (rows)\nprint(pd.concat([df1, df2], ignore_index=True))\n\n# With unequal columns — NaN for missing\nprint(pd.concat([df1, df3], ignore_index=True))\n\n# Horizontal stack (columns)\nnames = pd.DataFrame({"name":["Alice","Bob","Cara"]})\nscores = pd.DataFrame({"score":[88,92,75]})\nprint(pd.concat([names, scores], axis=1))'),
    DIVIDER,

    section(2, "`pd.merge` — SQL JOIN",
        "Joins on column values — the most powerful combine."),
    *example('employees = pd.DataFrame({\n    "emp_id":  [1,2,3,4],\n    "name":    ["Alice","Bob","Cara","Dan"],\n    "dept_id": [10,20,10,30],\n})\ndepts = pd.DataFrame({\n    "dept_id":  [10,20,40],\n    "dept_name":["Engineering","HR","Finance"],\n})\n\n# INNER join (default) — only matching rows\nprint(pd.merge(employees, depts, on="dept_id"))\n\n# LEFT join — all employees, NaN for missing dept\nprint(pd.merge(employees, depts, on="dept_id", how="left"))\n\n# RIGHT join\nprint(pd.merge(employees, depts, on="dept_id", how="right"))\n\n# OUTER join\nprint(pd.merge(employees, depts, on="dept_id", how="outer"))'),
    DIVIDER,

    section(3, "Join types — visual reference",
        "| `how` | Rows kept |\n"
        "|-------|----------|\n"
        "| `inner` | Only rows with matching key in BOTH (default) |\n"
        "| `left`  | All rows from left; NaN where right has no match |\n"
        "| `right` | All rows from right; NaN where left has no match |\n"
        "| `outer` | All rows from both; NaN where no match |\n"
        "| `cross` | Cartesian product (every row × every row) |\n"),
    DIVIDER,

    section(4, "Merging on different key names",
        "Use `left_on` / `right_on` when key columns have different names."),
    *example('orders = pd.DataFrame({"order_id":[1,2,3],"cust_id":[101,102,101],"amount":[50,80,30]})\ncustomers = pd.DataFrame({"customer_id":[101,102,103],"customer_name":["Alice","Bob","Cara"]})\n\nresult = pd.merge(orders, customers,\n                  left_on="cust_id",\n                  right_on="customer_id")\nprint(result.drop(columns="customer_id"))'),
    DIVIDER,

    section(5, "Multi-key merge and merge indicator",
        "`indicator=True` adds a `_merge` column — great for diagnosing join results."),
    *example('left  = pd.DataFrame({"year":[2022,2022,2023],"dept":["Eng","HR","Eng"],"budget":[100,50,110]})\nright = pd.DataFrame({"year":[2022,2023,2023],"dept":["Eng","Eng","HR"],"headcount":[10,11,6]})\n\nresult = pd.merge(left, right, on=["year","dept"], how="outer", indicator=True)\nprint(result)'),
    DIVIDER,

    section(6, "`.join` — merge on index",
        "Syntactic sugar when both DataFrames share a meaningful index."),
    *example('left = pd.DataFrame({"score":[88,92,75]}, index=["Alice","Bob","Cara"])\nright = pd.DataFrame({"city":["Paris","Tokyo","London"]}, index=["Alice","Cara","Dan"])\n\nprint(left.join(right))               # left join on index\nprint(left.join(right, how="outer"))  # outer join'),
    DIVIDER,

    section(7, "Diagnosing merge problems",
        "Common issues and how to catch them before they cause silent bugs."),
    *example('emp = pd.DataFrame({"id":[1,2,2,3],"name":["A","B","B2","C"]})\ndep = pd.DataFrame({"id":[2,3,4],"dept":["HR","Eng","Sales"]})\n\n# Check key uniqueness BEFORE merging\nprint("emp id unique?", emp["id"].is_unique)     # False — duplicate key!\nprint("dep id unique?", dep["id"].is_unique)\n\nresult = pd.merge(emp, dep, on="id", how="left", validate="m:1")\n# validate raises if the m:1 relationship is violated'),

    tricks([
        "`pd.merge(..., suffixes=('_left','_right'))` when both DataFrames have same column names.",
        "`pd.merge_asof` — nearest-key join for time-series data (e.g., trades + quotes).",
        "`pd.concat([df1,df2], keys=['a','b'])` creates a MultiIndex — useful for provenance.",
        "`df1.merge(df2, on='key', validate='1:1')` raises on unexpected duplicates — a safety net.",
        "`pd.merge(..., indicator=True)['_merge'].value_counts()` — quick audit of join quality.",
    ]),

    facts([
        "`pd.merge` is modeled directly on SQL JOIN semantics — same mental model works.",
        "An inner join on a non-unique key produces a Cartesian product of matching rows — can silently explode row count.",
        "`pd.concat` with `ignore_index=True` resets the integer index — almost always what you want.",
        "`merge_asof` is used for order-book matching and event-based data — sorted order required.",
    ]),

    pitfalls([
        "Merging on a **non-unique key** without noticing → row explosion (many-to-many).",
        "Column name collision after merge → pandas auto-adds `_x` / `_y` suffixes — use `suffixes=` to control.",
        "`pd.concat` on DataFrames with different columns produces NaN silently — check `shape` before and after.",
        "Using `join` when you mean `merge` — `join` is index-based; `merge` is column-value-based.",
    ]),

    *practice(
        warmup=[
            "Stack two DataFrames vertically with `concat`.",
            "Inner join employees to departments on `dept_id`.",
            "Left join to keep all employees even if their dept is missing.",
        ],
        core=[
            "Merge orders and customers where key names differ (`cust_id` vs `customer_id`).",
            "Perform an outer join and use `indicator=True` to see unmatched rows.",
            "Check key uniqueness before merging — validate `m:1`.",
            "After a merge, drop duplicate key columns and rename `_x`/`_y` suffixes.",
        ],
        challenge=[
            "Multi-key merge on `(year, dept)` — outer join — show rows from each side.",
            "Simulate a SQL LEFT ANTI JOIN: rows in A that have NO match in B.",
            "Use `merge_asof` to match trades to the closest prior price quote.",
        ],
    ),
    solutions("""import pandas as pd, numpy as np

df1 = pd.DataFrame({"name":["A","B"],"score":[88,92]})
df2 = pd.DataFrame({"name":["C","D"],"score":[75,91]})
print(pd.concat([df1,df2], ignore_index=True))

emp = pd.DataFrame({"id":[1,2,3,4],"name":["A","B","C","D"],"dept_id":[10,20,10,30]})
dpt = pd.DataFrame({"dept_id":[10,20,40],"dept":["Eng","HR","Fin"]})

print(pd.merge(emp, dpt, on="dept_id"))
print(pd.merge(emp, dpt, on="dept_id", how="left"))

orders = pd.DataFrame({"oid":[1,2,3],"cust_id":[101,102,101]})
custs  = pd.DataFrame({"customer_id":[101,102],"cname":["Alice","Bob"]})
print(pd.merge(orders, custs, left_on="cust_id", right_on="customer_id").drop(columns="customer_id"))

outer = pd.merge(emp, dpt, on="dept_id", how="outer", indicator=True)
print(outer)

# Anti-join: rows in emp with no matching dept
anti = pd.merge(emp, dpt, on="dept_id", how="left", indicator=True)
anti = anti[anti["_merge"]=="left_only"].drop(columns="_merge")
print("anti-join:", anti)

# merge_asof
trades = pd.DataFrame({"time":pd.to_datetime(["09:00","09:02","09:05"]),"symbol":["AAPL"]*3,"qty":[100,50,75]})
quotes = pd.DataFrame({"time":pd.to_datetime(["08:59","09:01","09:04"]),"symbol":["AAPL"]*3,"price":[150.0,151.0,152.0]})
print(pd.merge_asof(trades.sort_values("time"), quotes.sort_values("time"), on="time", by="symbol"))
"""),

    quiz([
        ("Default join type in `pd.merge`?", "Inner join — only matching rows."),
        ("How to stack DataFrames vertically?", "`pd.concat([df1,df2], ignore_index=True)`."),
        ("What does `indicator=True` add?", "A `_merge` column: `both`, `left_only`, or `right_only`."),
        ("How to catch row explosion before it happens?", "`validate='1:1'` or `'m:1'` — raises if uniqueness is violated."),
    ]),

    recap([
        "`concat` — stack; `merge` — join on column values; `join` — merge on index.",
        "Inner / left / right / outer — same semantics as SQL.",
        "Always check key uniqueness before merging to avoid row explosion.",
        "`indicator=True` is your best debugging tool for joins.",
    ]),

    next_lesson("15", "Pivot Tables and Reshaping"),
])

print("\nPandas Part 2b (lessons 13-14) built in", ROOT.resolve())
