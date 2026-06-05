"""Pandas notebooks Part 3 — lessons 15-20 (advanced + mega practice)."""
from _pd_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, ROOT,
)

# =============================================================================
# 15 — Pivot Tables & Reshaping
# =============================================================================
build_notebook("15_Pivot_Tables.ipynb", [
    banner("15", "Pivot Tables and Reshaping",
           "Reshape data: wide ↔ long, pivot_table, melt, stack, unstack.",
           learn=[
               "`pivot_table` — Excel-style aggregation",
               "`melt` — wide to long (unpivot)",
               "`stack` / `unstack` — flip between index and columns",
               "`crosstab` — quick frequency cross-tabulation",
           ],
           prereq=["groupby", "merging"]),
    DIVIDER,

    section(1, "`pivot_table` — the Excel pivot",
        "Equivalent to an Excel PivotTable — group + aggregate in a 2-D grid."),
    *example('import pandas as pd\nimport numpy as np\n\ndf = pd.DataFrame({\n    "year":   [2022,2022,2022,2023,2023,2023],\n    "dept":   ["Eng","HR","Sales","Eng","HR","Sales"],\n    "q1":     [100,50,80,110,55,90],\n    "budget": [200,100,150,220,110,160],\n})\n\npt = pd.pivot_table(df,\n    values="q1",\n    index="year",\n    columns="dept",\n    aggfunc="sum",\n    fill_value=0,\n    margins=True,    # add row/col totals\n    margins_name="Total"\n)\nprint(pt)'),
    DIVIDER,

    section(2, "Multiple values and aggfuncs",
        "Pivot with multiple value columns or multiple aggregation functions."),
    *example('# Multiple value columns\nprint(pd.pivot_table(df, values=["q1","budget"], index="year", columns="dept", aggfunc="sum", fill_value=0))\n\n# Multiple aggfuncs\nprint(pd.pivot_table(df, values="q1", index="dept", aggfunc=["mean","sum","count"]))'),
    DIVIDER,

    section(3, "`melt` — wide to long",
        "Unpivot: collapse several columns into key-value rows."),
    *example('wide = pd.DataFrame({\n    "name":  ["Alice","Bob","Cara"],\n    "math":  [80,90,70],\n    "sci":   [75,85,90],\n    "eng":   [88,72,68],\n})\n# Melt: one row per (name, subject, score)\nlong = pd.melt(wide, id_vars=["name"],\n               value_vars=["math","sci","eng"],\n               var_name="subject",\n               value_name="score")\nprint(long.sort_values(["name","subject"]))'),
    DIVIDER,

    section(4, "`stack` / `unstack`",
        "Move column level → row index (`stack`) and back (`unstack`)."),
    *example('df4 = pd.DataFrame({\n    ("2022","Eng"):  [100],\n    ("2022","HR"):   [50],\n    ("2023","Eng"):  [110],\n    ("2023","HR"):   [55],\n}, index=["Q1"])\ndf4.columns = pd.MultiIndex.from_tuples(df4.columns, names=["year","dept"])\nprint(df4)\nprint(df4.stack())        # move dept → row\nprint(df4.stack().unstack())  # back to original'),
    DIVIDER,

    section(5, "`crosstab` — frequency tables",
        "Quick two-way frequency table — great for categorical data."),
    *example('df5 = pd.DataFrame({\n    "dept":    ["Eng","HR","Eng","Sales","HR","Eng","Sales","HR"],\n    "grade":   ["A","B","A","C","B","A","B","C"],\n    "gender":  ["F","M","F","M","F","M","F","M"],\n})\n\n# Frequency table\nprint(pd.crosstab(df5["dept"], df5["grade"]))\n\n# Normalise to percentages\nprint(pd.crosstab(df5["dept"], df5["grade"], normalize="index").round(2))\n\n# Add totals\nprint(pd.crosstab(df5["dept"], df5["grade"], margins=True))'),

    tricks([
        "`pivot_table(observed=True)` speeds up categorical columns by ignoring unseen categories.",
        "`melt` + `pivot_table` is the standard wide→long→pivot workflow for reshaping surveys.",
        "`pd.crosstab(..., values=col, aggfunc='mean')` computes group means instead of frequencies.",
        "`df.pivot(index, columns, values)` is like `pivot_table` but raises on duplicate (index, column) combos.",
        "`stack(level=-1)` stacks the innermost column level by default.",
    ]),

    facts([
        "Excel PivotTables and pandas `pivot_table` were developed independently but arrived at the same interface.",
        "`melt` is the pandas equivalent of SQL `UNPIVOT` and R's `tidyr::pivot_longer`.",
        "`stack`/`unstack` operate on `MultiIndex` structures — they become essential in time-series analysis.",
    ]),

    pitfalls([
        "`df.pivot` (no `_table`) raises `ValueError` on duplicate entries — use `pivot_table` with `aggfunc`.",
        "After `pivot_table`, column names may be a `MultiIndex` — flatten with `df.columns = ['_'.join(c) for c in df.columns]`.",
        "`melt` without specifying `id_vars` will melt ALL columns — always specify.",
    ]),

    *practice(
        warmup=[
            "Create a pivot table of average salary by dept and year.",
            "Melt a wide DataFrame (one column per month) into long format.",
            "Use `crosstab` to count dept × grade combinations.",
        ],
        core=[
            "Pivot with multiple aggfuncs (mean + count) and flatten the MultiIndex columns.",
            "Melt then `groupby` — compute average score per subject.",
            "Use `stack` to move column level to row index, then `unstack` to restore.",
            "Add `margins=True` to a pivot_table to see row and column totals.",
        ],
        challenge=[
            "Normalised crosstab: show the % of each grade within each department.",
            "Wide survey data (q1…q10 columns) → long format → per-question mean → back to wide.",
            "Multi-level pivot_table: rows=year, columns=(dept, metric), then flatten column names.",
        ],
    ),
    solutions("""import pandas as pd, numpy as np

df = pd.DataFrame({"year":[2022,2022,2023,2023],"dept":["Eng","HR","Eng","HR"],
                   "salary":[70000,50000,75000,52000]})
print(pd.pivot_table(df, values="salary", index="year", columns="dept", aggfunc="mean"))

wide = pd.DataFrame({"name":["A","B"],"jan":[100,200],"feb":[110,190],"mar":[120,210]})
long = pd.melt(wide, id_vars="name", var_name="month", value_name="sales")
print(long)

df2 = pd.DataFrame({"dept":["Eng","HR","Eng","Sales"],"grade":["A","B","A","C"]})
print(pd.crosstab(df2["dept"], df2["grade"]))

# Multi aggfunc + flatten
pt = pd.pivot_table(df, values="salary", index="dept", aggfunc=["mean","count"])
pt.columns = ["_".join(c).strip() for c in pt.columns]
print(pt)

# Normalised crosstab
print(pd.crosstab(df2["dept"], df2["grade"], normalize="index").round(2))
"""),

    quiz([
        ("Difference `pivot` vs `pivot_table`?", "`pivot` raises on duplicate keys; `pivot_table` aggregates them."),
        ("What does `melt` do?", "Wide → long: collapses multiple columns into key-value rows."),
        ("How to add row/column totals to pivot_table?", "`margins=True, margins_name='Total'`."),
        ("`stack` does what?", "Moves the innermost column level into the row index."),
    ]),

    recap([
        "`pivot_table` = Excel pivot: rows × columns × aggfunc.",
        "`melt` = wide → long (tidy format).",
        "`stack`/`unstack` = move index ↔ columns for MultiIndex DataFrames.",
        "`crosstab` = quick categorical frequency table.",
    ]),

    next_lesson("16", "Time Series and Dates"),
])


# =============================================================================
# 16 — Time Series & Dates
# =============================================================================
build_notebook("16_Time_Series.ipynb", [
    banner("16", "Time Series and Dates",
           "pandas is a time-series powerhouse — dates, resampling, rolling windows.",
           learn=[
               "Parse dates with `pd.to_datetime` and the `dt` accessor",
               "DatetimeIndex — the backbone of time-series analysis",
               "Resample: downsample and upsample time series",
               "Rolling and expanding windows",
               "Date arithmetic and offsets",
           ],
           prereq=["DataFrame", "data types"]),
    DIVIDER,

    section(1, "Creating and parsing datetimes",
        "Get your dates into `datetime64` — everything else follows."),
    *example('import pandas as pd\nimport numpy as np\n\n# Parse from strings\ndates = pd.to_datetime(["2024-01-15","2024-06-30","2023-12-01"])\nprint(dates)\n\n# From a column\ndf = pd.DataFrame({"date":["2024-01-15","2024-02-28","2024-03-31"],"value":[100,120,115]})\ndf["date"] = pd.to_datetime(df["date"])\nprint(df.dtypes)\n\n# Generate a date range\nrng = pd.date_range("2024-01-01", periods=6, freq="MS")  # month start\nprint(rng)'),
    DIVIDER,

    section(2, "The `dt` accessor",
        "Extract components from a datetime Series."),
    *example('df["year"]    = df["date"].dt.year\ndf["month"]   = df["date"].dt.month\ndf["month_name"] = df["date"].dt.month_name()\ndf["quarter"] = df["date"].dt.quarter\ndf["dayofweek"] = df["date"].dt.dayofweek   # 0=Monday\ndf["weekday_name"] = df["date"].dt.day_name()\nprint(df)'),
    DIVIDER,

    section(3, "DatetimeIndex — time-series DataFrames",
        "Set the date column as the index to unlock resample, truncate, and smart slicing."),
    *example('rng = pd.date_range("2024-01-01", periods=90, freq="D")\nnp.random.seed(42)\nts = pd.Series(np.random.randn(90).cumsum() + 100, index=rng, name="price")\n\nprint(ts.head())\nprint(ts["2024-01"])          # slice by month string\nprint(ts["2024-01":"2024-02-15"])  # slice by date range\nprint(ts.resample("W").mean().head())   # weekly average'),
    DIVIDER,

    section(4, "Resampling — change time frequency",
        "`resample(rule)` + aggregation — like `groupby` for time."),
    *example('# Downsample daily → monthly\nprint(ts.resample("ME").agg({"price":["mean","min","max"]}) .head())\n\n# Upsample monthly → daily (fill forward)\nmonthly = ts.resample("ME").mean()\ndaily = monthly.resample("D").ffill()\nprint(daily.head(10))'),
    DIVIDER,

    section(5, "Rolling and expanding windows",
        "Moving averages, rolling statistics — essential for time-series analysis."),
    *example('print(ts.rolling(7).mean().head(15))    # 7-day moving average\nprint(ts.rolling(7).std().head(15))     # 7-day rolling std\nprint(ts.expanding().mean().head(10))   # expanding mean\nprint(ts.ewm(span=7).mean().head(10))  # exponentially weighted\n\n# Bollinger-band style\nmid  = ts.rolling(20).mean()\nstd  = ts.rolling(20).std()\nupper = mid + 2*std\nlower = mid - 2*std\nprint(pd.concat([ts, mid, upper, lower], axis=1, keys=["price","mid","upper","lower"]).tail())'),
    DIVIDER,

    section(6, "Date arithmetic and offsets",
        "Add/subtract time with `pd.DateOffset`, `pd.Timedelta`, and anchored offsets."),
    *example('today = pd.Timestamp("2024-06-15")\n\n# Timedelta arithmetic\nprint(today + pd.Timedelta(days=30))\nprint(today - pd.Timedelta(weeks=2))\n\n# DateOffset (business-calendar-aware)\nprint(today + pd.DateOffset(months=3))\nprint(today + pd.offsets.BDay(10))    # 10 business days\n\n# Timedelta between two dates\nd1 = pd.Timestamp("2024-01-01")\nd2 = pd.Timestamp("2024-06-15")\nprint((d2-d1).days)'),

    tricks([
        "`pd.date_range(start, end, freq='B')` — business days only.",
        "`ts.shift(1)` shifts all values one period forward — one-line lag feature.",
        "`ts.pct_change()` computes period-over-period percentage change.",
        "`ts.diff()` computes first difference — great for returns.",
        "`df.resample('QE').sum()` quarterly totals; `'YE'` for yearly.",
        "`pd.to_datetime(df['col'], format='%Y%m%d')` — explicit format is 50× faster on large data.",
    ]),

    facts([
        "pandas time-series functionality was built specifically for financial data analysis.",
        "`datetime64[ns]` stores time as nanoseconds since 1970-01-01 — precise to 1 billionth of a second.",
        "The `resample` method was modeled on R's `xts::apply.monthly` function.",
        "pandas 2.0 introduced `datetime64[s]` / `[ms]` / `[us]` — choose lower resolution to save memory.",
    ]),

    pitfalls([
        "Mixing timezone-aware and timezone-naive timestamps raises `TypeError`.",
        "`resample` requires a `DatetimeIndex` — not a column. Call `df.set_index('date')` first.",
        "`rolling(n)` returns NaN for the first `n-1` rows — handle before aggregating.",
        "String slicing on DatetimeIndex like `ts['2024']` is inclusive on both ends — convenient but different from `.iloc`.",
    ]),

    *practice(
        warmup=[
            "Parse a list of date strings into a `DatetimeIndex`.",
            "Extract year, month, day_of_week from a datetime column.",
            "Create a daily date range for all of 2024.",
        ],
        core=[
            "Load or create a daily time series, then resample to weekly and monthly averages.",
            "Compute a 7-day rolling mean and plot (or print) alongside original.",
            "Use `shift(1)` to create a lag column and compute day-over-day change.",
            "Filter rows from a DatetimeIndex for a specific year or month using string slicing.",
        ],
        challenge=[
            "Compute a Bollinger Band (20-day SMA ± 2σ) on a simulated price series.",
            "Resample to business-day frequency and forward-fill gaps.",
            "Calculate annualised volatility: `daily_std * sqrt(252)` using rolling.",
        ],
    ),
    solutions("""import pandas as pd, numpy as np

dates = pd.to_datetime(["2024-01-15","2024-06-30","2023-12-01"])
print(dates)

rng = pd.date_range("2024-01-01","2024-12-31",freq="D")
np.random.seed(42)
ts = pd.Series(np.random.randn(len(rng)).cumsum()+100, index=rng, name="price")

df = ts.to_frame()
df["year"]  = df.index.year
df["month"] = df.index.month
df["dow"]   = df.index.day_name()
print(df.head())

print(ts.resample("W").mean().head())
print(ts.resample("ME").mean().head())

roll = ts.rolling(7).mean()
print(pd.concat([ts, roll], axis=1, keys=["raw","7d_ma"]).head(10))

lag = pd.concat([ts, ts.shift(1)], axis=1, keys=["today","yesterday"])
lag["change"] = lag["today"] - lag["yesterday"]
print(lag.head())

print(ts["2024-01"])

# Bollinger
mid   = ts.rolling(20).mean()
std   = ts.rolling(20).std()
bb = pd.concat([ts, mid, mid+2*std, mid-2*std], axis=1, keys=["price","sma","upper","lower"])
print(bb.tail())

# Annualised vol
annual_vol = ts.pct_change().rolling(30).std() * np.sqrt(252)
print(annual_vol.tail())
"""),

    quiz([
        ("How to set a column as DatetimeIndex?", "`df['date'] = pd.to_datetime(df['date']); df = df.set_index('date')`."),
        ("What does `resample('ME')` do?", "Aggregates to month-end frequency — like `groupby` for time."),
        ("How to compute a 7-day moving average?", "`ts.rolling(7).mean()`."),
        ("`ts.shift(1)` does what?", "Shifts all values one period forward — creates a lag feature."),
    ]),

    recap([
        "`pd.to_datetime` parses strings; `dt` accessor extracts components.",
        "`DatetimeIndex` + `resample` = powerful time-based aggregation.",
        "`rolling(n)` → moving window stats; `expanding()` → cumulative stats.",
        "`shift`, `diff`, `pct_change` — standard time-series feature engineering.",
    ]),

    next_lesson("17", "Plotting with pandas"),
])


# =============================================================================
# 17 — Plotting
# =============================================================================
build_notebook("17_Plotting.ipynb", [
    banner("17", "Plotting with pandas",
           "Turn your DataFrame into charts in one line.",
           learn=[
               "The `df.plot` API — line, bar, histogram, scatter, box",
               "Customise titles, labels, colours, and figure size",
               "Plot time series directly",
               "Quick EDA plots",
           ],
           prereq=["DataFrame", "time series"]),
    DIVIDER,

    section(1, "Setup — matplotlib backend",
        "pandas plots via matplotlib — import it for finer control."),
    *example('import pandas as pd\nimport numpy as np\nimport matplotlib\nmatplotlib.use("Agg")   # non-interactive backend for scripts\nimport matplotlib.pyplot as plt\n\nprint("ready — all plot calls will generate figures")'),
    DIVIDER,

    section(2, "Line plot",
        "Default for time series."),
    *example('rng = pd.date_range("2024-01-01", periods=50, freq="B")\nnp.random.seed(42)\nts = pd.DataFrame({\n    "stock_A": (np.random.randn(50).cumsum() + 100),\n    "stock_B": (np.random.randn(50).cumsum() + 100),\n}, index=rng)\n\nax = ts.plot(figsize=(10,4), title="Stock Prices", ylabel="Price", grid=True)\nax.figure.tight_layout()\nax.figure.savefig("line_chart.png", dpi=80)\nprint("saved line_chart.png")'),
    DIVIDER,

    section(3, "Bar charts",
        "Compare categories."),
    *example('sales = pd.DataFrame({"Q1":[120,90,150],"Q2":[135,110,140],"Q3":[115,130,160]},\n                     index=["Eng","HR","Sales"])\n\nax = sales.plot.bar(figsize=(8,4), title="Quarterly Sales", ylabel="Amount", rot=0)\nax.figure.savefig("bar_chart.png", dpi=80)\n\n# Stacked bar\nax2 = sales.plot.barh(stacked=True, figsize=(8,4), title="Stacked")\nax2.figure.savefig("stacked_bar.png", dpi=80)\nprint("saved charts")'),
    DIVIDER,

    section(4, "Histogram & density",
        "Distribution of one numeric column."),
    *example('np.random.seed(1)\ndf = pd.DataFrame({"scores": np.random.normal(75, 10, 500)})\n\nax = df.plot.hist(bins=20, figsize=(8,4), title="Score Distribution", edgecolor="white")\nax.figure.savefig("histogram.png", dpi=80)\n\n# KDE\nax2 = df.plot.kde(figsize=(8,4), title="KDE")\nax2.figure.savefig("kde.png", dpi=80)\nprint("saved histogram and kde")'),
    DIVIDER,

    section(5, "Scatter and box plots",
        "Relationships and distributions."),
    *example('np.random.seed(2)\ndf2 = pd.DataFrame({"height": np.random.normal(170,10,100),"weight": np.random.normal(70,12,100)})\n\nax = df2.plot.scatter(x="height", y="weight", figsize=(7,5), title="Height vs Weight", alpha=0.5)\nax.figure.savefig("scatter.png", dpi=80)\n\n# Box plot — distribution per column\nax2 = df2.plot.box(figsize=(7,5), title="Box Plots")\nax2.figure.savefig("boxplot.png", dpi=80)\nprint("saved scatter and boxplot")'),
    DIVIDER,

    section(6, "Quick EDA plots",
        "Four plots that tell you most of what you need to know about a dataset."),
    *example('np.random.seed(3)\ndf3 = pd.DataFrame({"dept":["Eng","HR","Sales"]*30,\n                    "salary":np.random.normal(65000,15000,90).clip(30000)})\n\n# Distribution per group\ndf3.groupby("dept")["salary"].plot.kde(figsize=(8,4), legend=True, title="Salary KDE by Dept")\nplt.savefig("kde_by_dept.png", dpi=80)\nplt.close()\n\n# Value counts as bar\ndf3["dept"].value_counts().plot.bar(rot=0, figsize=(6,3), title="Dept Counts")\nplt.savefig("dept_counts.png", dpi=80)\nplt.close()\nprint("saved eda plots")'),

    tricks([
        "`df.plot(subplots=True, layout=(r,c))` plots every column in its own subplot.",
        "`df.plot(secondary_y=['col'])` — dual y-axis for columns with different scales.",
        "`pd.plotting.scatter_matrix(df)` — pairplot of all numeric columns.",
        "`df.plot(color=['#e74c3c','#3498db'])` — pass a list of hex colours.",
        "`ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha='right')` — rotate labels.",
        "`fig, ax = plt.subplots(); df.plot(ax=ax)` — plot onto a pre-created axis for full control.",
    ]),

    facts([
        "pandas `plot` wraps matplotlib — every `plot` returns an `Axes` object you can further customise.",
        "For production-quality plots, switch to seaborn or plotly — pandas `plot` is for quick EDA.",
        "`pd.plotting.bootstrap_plot` generates bootstrap uncertainty plots — rarely used but interesting.",
    ]),

    pitfalls([
        "Forget `plt.show()` or saving — your chart is created but invisible.",
        "Plotting string columns with `plot.bar` will fail if the column isn't used as index.",
        "In non-interactive environments (servers, scripts), set `matplotlib.use('Agg')` to avoid display errors.",
    ]),

    *practice(
        warmup=[
            "Create a line plot of a random time series.",
            "Plot a bar chart of value_counts for a categorical column.",
            "Plot a histogram of a numeric column.",
        ],
        core=[
            "Line plot with two columns on the same axes, grid, title, and saved to PNG.",
            "Stacked bar chart by department and quarter.",
            "Scatter plot of two numeric columns with alpha transparency.",
            "Box plot showing salary distribution per department.",
        ],
        challenge=[
            "4-subplot figure: histogram, KDE, box, and line for the same column.",
            "Dual-axis line plot: sales (bars) and growth% (line) on secondary y-axis.",
            "Use `pd.plotting.scatter_matrix` on a 4-column DataFrame.",
        ],
    ),
    solutions("""import pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = pd.date_range("2024-01-01", periods=50, freq="B")
np.random.seed(42)
ts = pd.Series(np.random.randn(50).cumsum()+100, index=rng)

# Line
ax = ts.plot(figsize=(8,3), title="Line", grid=True)
ax.figure.savefig("line.png", dpi=72); plt.close()

# Bar of value counts
s = pd.Series(["A","B","A","C","A","B"])
s.value_counts().plot.bar(rot=0, figsize=(5,3))
plt.savefig("vc_bar.png", dpi=72); plt.close()

# Histogram
pd.Series(np.random.normal(70,10,200)).plot.hist(bins=20, edgecolor="white", figsize=(6,3))
plt.savefig("hist.png", dpi=72); plt.close()

# Scatter
df = pd.DataFrame({"h":np.random.normal(170,10,100),"w":np.random.normal(70,12,100)})
df.plot.scatter("h","w", alpha=0.4, figsize=(6,4))
plt.savefig("scatter.png", dpi=72); plt.close()

# 4-subplot
fig, axes = plt.subplots(2,2,figsize=(10,8))
s2 = pd.Series(np.random.normal(75,10,500))
s2.plot.hist(bins=20, ax=axes[0,0], title="Histogram", edgecolor="white")
s2.plot.kde(ax=axes[0,1], title="KDE")
s2.plot.box(ax=axes[1,0], title="Box")
s2.plot(ax=axes[1,1], title="Line", alpha=0.7)
fig.tight_layout()
fig.savefig("4panel.png", dpi=72); plt.close()
print("all plots saved")
"""),

    quiz([
        ("What does `df.plot()` return?", "A matplotlib `Axes` object."),
        ("How to save a chart?", "`ax.figure.savefig('name.png')` or `plt.savefig('name.png')`."),
        ("How to plot two columns on same axes?", "`df[['col1','col2']].plot()` — both columns on one line plot."),
        ("What is `scatter_matrix`?", "A pairplot of all numeric columns — every combination as scatter + diagonal histogram."),
    ]),

    recap([
        "`df.plot(kind='...')` or `df.plot.bar()` — short syntax for common charts.",
        "Always capture the `Axes` object to set titles, labels, and save.",
        "For EDA: histogram, KDE, box, scatter_matrix cover most bases.",
        "For production: use seaborn or plotly — pandas `plot` is for quick looks.",
    ]),

    next_lesson("18", "Performance and Memory"),
])


# =============================================================================
# 18 — Performance & Memory
# =============================================================================
build_notebook("18_Performance_Memory.ipynb", [
    banner("18", "Performance and Memory Optimization",
           "Make pandas fast — by avoiding what makes it slow.",
           learn=[
               "Measure memory with `memory_usage`",
               "Downcast dtypes to reduce memory",
               "Vectorised operations vs apply — timing both",
               "`eval` and `query` for fast expressions",
               "Chunked reading for large files",
           ],
           prereq=["data types", "apply/map"]),
    DIVIDER,

    section(1, "Memory usage",
        "Profile your DataFrame before optimising."),
    *example('import pandas as pd\nimport numpy as np\n\nnp.random.seed(42)\nn = 100_000\ndf = pd.DataFrame({\n    "id":     range(n),\n    "cat":    np.random.choice(["A","B","C","D"], n),\n    "value":  np.random.randn(n),\n    "flag":   np.random.choice([True,False], n),\n})\n\nprint(df.info(memory_usage="deep"))\nprint("\\nMemory per column (KB):")\nprint((df.memory_usage(deep=True) / 1024).round(1))'),
    DIVIDER,

    section(2, "Downcasting dtypes",
        "The single biggest memory win for numeric data."),
    *example('df_opt = df.copy()\n\n# String → category\nprint("cat before:", df_opt["cat"].memory_usage(deep=True)/1024, "KB")\ndf_opt["cat"] = df_opt["cat"].astype("category")\nprint("cat after :", df_opt["cat"].memory_usage(deep=True)/1024, "KB")\n\n# float64 → float32 (halves memory, loses a tiny bit of precision)\ndf_opt["value"] = df_opt["value"].astype("float32")\n\n# int64 → int32 or int16\ndf_opt["id"] = pd.to_numeric(df_opt["id"], downcast="integer")\n\nprint("\\nBefore:", df.memory_usage(deep=True).sum() // 1024, "KB")\nprint("After :", df_opt.memory_usage(deep=True).sum() // 1024, "KB")'),
    DIVIDER,

    section(3, "Vectorised vs apply — always time both",
        "apply = Python loop; vectorised = C loop. The difference is orders of magnitude."),
    *example('import time\n\ndf2 = pd.DataFrame({"x": np.random.randn(500_000)})\n\n# apply — slow\nt = time.perf_counter()\ndf2["slow"] = df2["x"].apply(lambda x: x * 2 + 1)\nprint(f"apply:    {time.perf_counter()-t:.4f}s")\n\n# vectorised — fast\nt = time.perf_counter()\ndf2["fast"] = df2["x"] * 2 + 1\nprint(f"vector:   {time.perf_counter()-t:.4f}s")\n\n# np.where — fast conditional\nt = time.perf_counter()\ndf2["label"] = np.where(df2["x"] > 0, "pos", "neg")\nprint(f"np.where: {time.perf_counter()-t:.4f}s")'),
    DIVIDER,

    section(4, "`eval` and `query` — fast expression evaluator",
        "For DataFrames > 10 000 rows, `eval`/`query` can be faster than standard operations."),
    *example('df3 = pd.DataFrame({"a": np.random.randn(200_000), "b": np.random.randn(200_000)})\n\n# Standard\nt = time.perf_counter()\nresult1 = df3["a"] + df3["b"] * 2\nprint(f"standard: {time.perf_counter()-t:.4f}s")\n\n# eval\nt = time.perf_counter()\nresult2 = df3.eval("a + b * 2")\nprint(f"eval:     {time.perf_counter()-t:.4f}s")\n\n# query\nt = time.perf_counter()\nresult3 = df3.query("a > 1 and b > 1")\nprint(f"query:    {time.perf_counter()-t:.4f}s, rows:", len(result3))'),
    DIVIDER,

    section(5, "Chunked reading — files too big to fit in RAM",
        "`chunksize` returns an iterator — process one chunk at a time."),
    *example('# Write a big CSV\nbig = pd.DataFrame({"x":range(100_000),"y":np.random.randn(100_000)})\nbig.to_csv("big.csv", index=False)\n\n# Process in chunks — sum without loading all at once\ntotal_sum = 0\nfor chunk in pd.read_csv("big.csv", chunksize=10_000):\n    total_sum += chunk["x"].sum()\nprint("total sum:", total_sum)\n\n# Or collect chunks then concat (if RAM allows after filtering)\nchunks = [chunk[chunk["y"] > 2] for chunk in pd.read_csv("big.csv", chunksize=10_000)]\nfiltered = pd.concat(chunks, ignore_index=True)\nprint("rows after filter:", len(filtered))'),
    DIVIDER,

    section(6, "General performance rules",
        "| Rule | Why |\n"
        "|------|----|\n"
        "| Prefer vectorised ops | C speed, not Python speed |\n"
        "| Use `category` dtype | 10× less memory for strings |\n"
        "| Downcast numerics | float32 saves 50% vs float64 |\n"
        "| `query` for filtering | faster + readable |\n"
        "| `usecols` on read | only load needed columns |\n"
        "| `chunksize` for big files | constant RAM footprint |\n"
        "| Avoid row-wise `apply` | use `np.where`, vectorised math |\n"
        "| Use Parquet instead of CSV | 5-10× smaller, much faster reads |"),

    tricks([
        "`df.select_dtypes(include='float64').apply(pd.to_numeric, downcast='float')` — one-liner float downcast.",
        "`pd.read_csv(..., engine='pyarrow')` — dramatically faster CSV parsing in pandas 2.",
        "`df.to_parquet('data.parquet')` + `pd.read_parquet` — the fast modern alternative to CSV.",
        "`%%timeit` in Jupyter — measure cells automatically.",
        "`df.eval('c = a + b', inplace=True)` — eval can assign columns directly.",
    ]),

    facts([
        "A float64 column takes 8 bytes per value; float32 takes 4; float16 takes 2 — but float16 overflows above 65 504.",
        "pandas `eval` uses `numexpr` internally (if installed) — avoids creating intermediate arrays.",
        "Parquet uses columnar compression — integer columns often compress 10× vs CSV.",
        "Processing CSV in chunks with constant RAM is called **out-of-core** computing.",
    ]),

    pitfalls([
        "float32 loses precision — don't use for financial calculations requiring exactness.",
        "`eval` doesn't support all pandas operations — test first.",
        "Downcasting before filtering can give wrong results if you downcast too aggressively.",
        "Reading a big CSV without `chunksize` when RAM < file size will kill the process.",
    ]),

    *practice(
        warmup=[
            "Print `memory_usage(deep=True)` for a DataFrame with 100 000 rows.",
            "Convert a string column to `category` and measure the memory saving.",
            "Time `apply(lambda x: x*2)` vs vectorised `*2` on 100 000 rows.",
        ],
        core=[
            "Downcast a float64 column to float32 and an int64 to int32.",
            "Use `eval` to add a computed column without Python operators.",
            "Read a 100 000-row CSV in chunks of 5000, summing a column.",
            "Use `query` and time it vs boolean masking on a 500 000-row DataFrame.",
        ],
        challenge=[
            "Write a `optimize_dtypes(df)` function that auto-downcasts all numerics and categorizes low-cardinality strings.",
            "Save a DataFrame as both CSV and Parquet; compare file size and read speed.",
            "Process a large CSV in chunks — filter rows and write matching rows to a new CSV incrementally.",
        ],
    ),
    solutions("""import pandas as pd, numpy as np, time

np.random.seed(1)
n = 100_000
df = pd.DataFrame({"cat":np.random.choice(list("ABCD"),n),"val":np.random.randn(n),"id":range(n)})

print(df.memory_usage(deep=True).sum()//1024,"KB before")
df["cat"] = df["cat"].astype("category")
df["val"] = df["val"].astype("float32")
df["id"]  = df["id"].astype("int32")
print(df.memory_usage(deep=True).sum()//1024,"KB after")

# Benchmark
t0=time.perf_counter(); df["slow"]=df["val"].apply(lambda x:x*2); print("apply:",time.perf_counter()-t0)
t0=time.perf_counter(); df["fast"]=df["val"]*2; print("vector:",time.perf_counter()-t0)

# eval
df2=pd.DataFrame({"a":np.random.randn(200_000),"b":np.random.randn(200_000)})
df2.eval("c = a + b * 2", inplace=True)
print(df2.head(2))

# optimize_dtypes
def optimize_dtypes(df, cat_threshold=0.1):
    result = df.copy()
    for col in result.columns:
        if pd.api.types.is_integer_dtype(result[col]):
            result[col] = pd.to_numeric(result[col], downcast="integer")
        elif pd.api.types.is_float_dtype(result[col]):
            result[col] = pd.to_numeric(result[col], downcast="float")
        elif result[col].dtype == object:
            if result[col].nunique() / len(result) < cat_threshold:
                result[col] = result[col].astype("category")
    return result
print(optimize_dtypes(df).dtypes)
"""),

    quiz([
        ("Biggest memory win for string columns?", "Convert to `category` dtype — stores only unique strings once."),
        ("Why is `apply` slow?", "It's a Python for-loop; vectorised ops execute in C."),
        ("When does `eval` help most?", "Large DataFrames (> 10 000 rows) with complex arithmetic expressions."),
        ("Alternative to CSV for large datasets?", "Parquet — columnar, compressed, much faster to read."),
    ]),

    recap([
        "Always `info(memory_usage='deep')` to profile before optimising.",
        "Category dtype + numeric downcast = biggest memory wins.",
        "Vectorised > eval > apply — in that order for speed.",
        "Parquet is the modern replacement for CSV for stored data.",
    ]),

    next_lesson("19", "Best Practices"),
])


# =============================================================================
# 19 — Best Practices
# =============================================================================
build_notebook("19_Best_Practices.ipynb", [
    banner("19", "Best Practices, Chaining and Pitfalls",
           "Write pandas that is fast, readable, and free of silent bugs.",
           learn=[
               "Method chaining with `pipe` and `assign`",
               "SettingWithCopyWarning — what it means and how to fix it",
               "Avoiding common silent bugs",
               "A real-world data-cleaning workflow",
           ],
           prereq=["all pandas lessons"]),
    DIVIDER,

    section(1, "Method chaining — pandas Zen",
        "Chain operations instead of mutating — easier to read, debug, and test."),
    *example('import pandas as pd\nimport numpy as np\n\nraw = pd.DataFrame({\n    "  Name ":   ["Alice","Bob","  Cara  ",None,"Eve"],\n    "Salary $":  ["70,000","50,000","abc","60,000","55,000"],\n    "Dept":      ["Eng","HR","Eng","Sales",None],\n})\n\nclean = (\n    raw\n    .rename(columns=str.strip)           # strip column whitespace\n    .rename(columns=lambda c: c.lower().replace(" ","_").replace("$","").strip("_"))\n    .assign(\n        name    = lambda d: d["name"].str.strip().fillna("Unknown"),\n        salary  = lambda d: pd.to_numeric(\n                    d["salary_"].str.replace(",","",regex=False), errors="coerce"),\n        dept    = lambda d: d["dept"].fillna("Unknown"),\n    )\n    .drop(columns=["salary_"])\n    .dropna(subset=["salary"])\n    .reset_index(drop=True)\n)\nprint(clean)'),
    DIVIDER,

    section(2, "SettingWithCopyWarning — understand it",
        "The most common warning — and silent bug — in pandas."),
    *example('df = pd.DataFrame({"a":[1,2,3],"b":[4,5,6]})\n\n# BAD — chain indexing. May or may not modify original\ntry:\n    subset = df[df["a"] > 1]   # could be a VIEW or a COPY\n    subset["b"] = 99             # SettingWithCopyWarning!\nexcept Exception as e:\n    print(e)\n\n# GOOD — loc on the original DataFrame\ndf.loc[df["a"] > 1, "b"] = 99\nprint(df)\n\n# GOOD — explicit copy if you want a separate DataFrame\nsubset = df[df["a"] > 1].copy()\nsubset["b"] = 0   # safe — modifies the copy'),
    DIVIDER,

    section(3, "Column creation patterns — best → worst",
        "| Pattern | Verdict |\n"
        "|---------|--------|\n"
        "| `df.assign(c = ...)` | ✅ best — chainable, new DataFrame |\n"
        "| `df.loc[:, 'c'] = ...` | ✅ explicit and safe |\n"
        "| `df['c'] = ...` | ✅ works in most cases |\n"
        "| `df['a']['b'] = ...` | ❌ chain indexing — always bug |\n"
        "| `copy['c'] = ...` | ✅ fine if `copy` is a real `.copy()` |"),
    DIVIDER,

    section(4, "Common silent bugs",
        "Things pandas does silently that produce wrong results."),
    *example('# 1. Chained assignment — already covered above\n\n# 2. Index alignment surprises\na = pd.Series([1,2,3], index=[0,1,2])\nb = pd.Series([10,20,30], index=[1,2,3])\nprint(a + b)   # index 0 and 3 → NaN. Intentional?\n\n# 3. inplace=True in a chain — returns None!\ndf2 = pd.DataFrame({"x":[3,1,2]})\nresult = df2.sort_values("x", inplace=True)  # result is None!\nprint(result)  # None — easy bug\n\n# 4. groupby silently drops non-numeric columns\ndf3 = pd.DataFrame({"dept":["Eng","HR"],"score":[80,90],"name":["A","B"]})\nprint(df3.groupby("dept").mean(numeric_only=True))  # name disappears'),
    DIVIDER,

    section(5, "A real-world cleaning pipeline",
        "Putting it all together — the kind of code you\'d write on the job."),
    *example('import io\ncsv = """\nid,name,dept,salary,join_date\n1,  Alice Smith ,Eng ,70000,2020-01-15\n2,Bob,,50000,2019-06-01\n3, Cara O\'Brien ,Eng,abc,2021-03-20\n4,Dan Brown,SALES,60000,invalid\n5,,HR,55000,2020-08-10\n"""\nraw = pd.read_csv(io.StringIO(csv))\n\nclean = (\n    raw\n    # 1. Strip whitespace from column names and string columns\n    .rename(columns=str.strip)\n    .assign(\n        name      = lambda d: d["name"].str.strip(),\n        dept      = lambda d: d["dept"].str.strip().str.title().fillna("Unknown"),\n        salary    = lambda d: pd.to_numeric(d["salary"], errors="coerce"),\n        join_date = lambda d: pd.to_datetime(d["join_date"], errors="coerce"),\n    )\n    # 2. Impute / drop\n    .assign(salary = lambda d: d["salary"].fillna(d["salary"].median()))\n    .query("name.notna() and name != \'\'")\n    .reset_index(drop=True)\n)\nprint(clean)\nprint(clean.dtypes)'),

    tricks([
        "Wrap the whole pipeline in `(...)` — Python allows multi-line expressions inside parentheses.",
        "`df.pipe(fn, **kwargs)` passes extra arguments to the function — great for parameterised transforms.",
        "Write unit tests for each `pipe` function — they take a DataFrame and return a DataFrame, easy to test.",
        "`pd.options.mode.copy_on_write = True` (pandas 2.0+) — enables Copy-on-Write mode, eliminates `SettingWithCopyWarning`.",
        "Use `df.copy()` at the START of a function that receives a DataFrame — prevents modifying the caller's data.",
    ]),

    facts([
        "`SettingWithCopyWarning` was one of the most-searched pandas errors for years — pandas 2.0 introduced Copy-on-Write to fix it.",
        "Method chaining (fluent API) was popularised by jQuery in JS and dplyr in R — pandas adopted it progressively.",
        "`inplace=True` was always a design mistake — Wes McKinney publicly stated he regrets adding it.",
    ]),

    pitfalls([
        "**`inplace=True`** — breaks method chains and is being deprecated. Never use it.",
        "**Chained indexing** `df['a']['b']` — use `df.loc[rows, 'b']` instead.",
        "**Silent dtype coercion** — adding a float to an int column converts the whole column to float.",
        "**Index alignment** — always check that two Series you're operating on share the same index.",
    ]),

    *practice(
        warmup=[
            "Convert a two-step mutation into a single `assign` chain.",
            "Fix a `SettingWithCopyWarning` by replacing chained indexing with `.loc`.",
            "Sort and reset index in one chain without `inplace`.",
        ],
        core=[
            "Build a full cleaning pipeline for a messy CSV: strip names, coerce salary, parse dates, fill NaN.",
            "Use `pipe` to apply three separate cleaning functions in sequence.",
            "Identify two silent bugs in a given code snippet and fix them.",
            "Enable Copy-on-Write mode and verify chained assignment behavior.",
        ],
        challenge=[
            "Write a `clean_dataframe(df, schema)` function that validates and coerces types based on a schema dict.",
            "Build a test suite (using `assert`) for each pipe function in a cleaning pipeline.",
            "Compare two versions of the same pipeline (imperative vs chained) for readability and correctness.",
        ],
    ),
    solutions("""import pandas as pd, numpy as np, io

# Fix chained assignment
df = pd.DataFrame({"a":[1,2,3],"b":[4,5,6]})
df.loc[df["a"] > 1, "b"] = 99
print(df)

# Sort chain
df2 = pd.DataFrame({"x":[3,1,2],"y":["a","b","c"]})
df2 = df2.sort_values("x").reset_index(drop=True)
print(df2)

# Cleaning pipeline
csv = "name,salary,date\\n  Alice ,70000,2020-01-15\\n Bob,,bad\\n"
clean = (
    pd.read_csv(io.StringIO(csv))
    .rename(columns=str.strip)
    .assign(
        name   = lambda d: d["name"].str.strip(),
        salary = lambda d: pd.to_numeric(d["salary"], errors="coerce").fillna(0),
        date   = lambda d: pd.to_datetime(d["date"], errors="coerce"),
    )
    .reset_index(drop=True)
)
print(clean)

# Pipe functions
def strip_names(df):
    df = df.copy()
    df["name"] = df["name"].str.strip()
    return df

def fill_salary(df):
    df = df.copy()
    df["salary"] = df["salary"].fillna(df["salary"].median())
    return df

print(clean.pipe(strip_names).pipe(fill_salary))
"""),

    quiz([
        ("Why avoid `inplace=True`?", "It breaks method chains (returns None) and is being deprecated."),
        ("What triggers SettingWithCopyWarning?", "Chained indexing: `df['col'][row] = val` — pandas can't tell if it's a view or copy."),
        ("Safe way to set a value in a subset?", "`df.loc[condition, 'col'] = val` — direct loc assignment."),
        ("What does Copy-on-Write fix?", "Eliminates SettingWithCopyWarning by making all slices independent copies."),
    ]),

    recap([
        "Chain operations with `assign`, `pipe`, `query`, `rename` — avoid step-by-step mutations.",
        "Use `.loc[condition, col]` for conditional assignment — never chained indexing.",
        "Avoid `inplace=True` — always reassign.",
        "Copy-on-Write (`pd.options.mode.copy_on_write=True`) is the future of pandas.",
    ]),

    next_lesson("20", "Mega Practice"),
])

print("\nPandas Part 3 (lessons 15-19) built in", ROOT.resolve())
