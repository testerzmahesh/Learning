"""Pandas Mega Practice — notebook 20."""
from _pd_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, ROOT,
)

build_notebook("20_Mega_Practice.ipynb", [
    banner("20", "Mega Practice Workbook",
           "50+ pandas problems covering every lesson — the real test of your skills.",
           learn=[
               "Series & DataFrame fundamentals",
               "Cleaning, transforming, and aggregating",
               "Joining, pivoting, and reshaping",
               "Time series, plotting, and performance",
           ]),
    DIVIDER,

    md("## How to use this notebook\n\n"
       "- Work through each section in order.\n"
       "- Write your solution in the code cells.\n"
       "- Click **▶ Show solution** only after a genuine attempt.\n"
       "- Every problem is self-contained — create the data yourself.\n\n"
       "---"),

    # ── PART 1 ── Series & DataFrame ──────────────────────────────────────────
    md("## Part 1 · Series & DataFrame (problems 1–12)\n"),

    md("**1.** Create a `Series` of temperatures `[22, 18, 30, 25, 28]` for Mon–Fri.  "
       "Print the max, min, and the day with the highest temperature."),
    code("import pandas as pd\nimport numpy as np\n\n# Problem 1\n"),

    md("**2.** Build a `DataFrame` of 6 products with columns `product`, `category`, `price`, `stock`.  "
       "Print `shape`, `dtypes`, and the product with the lowest stock."),
    code("# Problem 2\n"),

    md("**3.** Two Series with overlapping but different indices — add them with `fill_value=0`."),
    code("# Problem 3\n"),

    md("**4.** Create a Series of 100 random integers (0–10). Use `value_counts` and find the mode."),
    code("# Problem 4\n"),

    md("**5.** Given a DataFrame, add a `full_label` column = `category + ': ' + product`."),
    code("# Problem 5\n"),

    md("**6.** Rename all columns to snake_case (strip, lowercase, replace spaces with `_`)."),
    code("# Problem 6\n"),

    md("**7.** Use `assign` to add `revenue = price * stock` and `in_stock = stock > 0` in one chain."),
    code("# Problem 7\n"),

    md("**8.** Drop all columns where all values are the same (zero variance)."),
    code("# Problem 8\n"),

    md("**9.** Set `product` as the index, lookup price for two products, then reset the index."),
    code("# Problem 9\n"),

    md("**10.** Use `.loc` to update prices for all products in category `Electronics` by +10%."),
    code("# Problem 10\n"),

    md("**11.** Sort the DataFrame by `category` ascending, then `price` descending."),
    code("# Problem 11\n"),

    md("**12.** Use `nlargest` to get the 3 most expensive products per category."),
    code("# Problem 12\n"),

    md("---\n## Part 2 · Reading, Cleaning & Types (problems 13–22)\n"),

    md("**13.** Parse a CSV string with semicolon delimiter, a header row to skip, and two columns to load."),
    code("# Problem 13\nimport io\n"),

    md("**14.** Read a CSV where the `salary` column has commas (`70,000`) and convert to float."),
    code("# Problem 14\n"),

    md("**15.** A DataFrame has `age` as string and `joined` as `DD/MM/YYYY` — fix both dtypes."),
    code("# Problem 15\n"),

    md("**16.** Convert a high-cardinality string column to `category`. Measure memory before & after."),
    code("# Problem 16\n"),

    md("**17.** Impute: mean for numeric columns, mode for categorical, `'Unknown'` for free-text."),
    code("# Problem 17\n"),

    md("**18.** Drop rows where salary is NaN AND name is NaN (both conditions must be true)."),
    code("# Problem 18\n"),

    md("**19.** Use `str.extract` to parse `'Alice (25)'` format into `name` and `age` columns."),
    code("# Problem 19\n"),

    md("**20.** Normalise a messy email column: strip, lowercase, remove leading/trailing dots."),
    code("# Problem 20\n"),

    md("**21.** Use `pd.to_numeric(errors='coerce')` and report how many values were coerced to NaN."),
    code("# Problem 21\n"),

    md("**22.** Downcast a float64 column to float32 and an int64 to int16. Compare memory."),
    code("# Problem 22\n"),

    md("---\n## Part 3 · GroupBy & Merging (problems 23–34)\n"),

    md("**23.** Group employees by `dept`, compute mean and max salary, and count head count."),
    code("# Problem 23\n"),

    md("**24.** Use `transform` to add `dept_avg_salary` without collapsing rows."),
    code("# Problem 24\n"),

    md("**25.** Use `groupby.filter` to keep only departments with ≥ 3 employees."),
    code("# Problem 25\n"),

    md("**26.** Named aggregation: `groupby('dept').agg(avg=('salary','mean'), top=('name','first'))`."),
    code("# Problem 26\n"),

    md("**27.** Get the top-2 earners per department using `groupby().apply(nlargest)`."),
    code("# Problem 27\n"),

    md("**28.** Inner join employees to departments; left join employees to projects."),
    code("# Problem 28\n"),

    md("**29.** Merge on different key names (`emp_id` left, `employee_id` right). Drop the redundant key."),
    code("# Problem 29\n"),

    md("**30.** Outer join with `indicator=True` — count rows that are `both` / `left_only` / `right_only`."),
    code("# Problem 30\n"),

    md("**31.** Simulate a LEFT ANTI JOIN — rows in A with no match in B."),
    code("# Problem 31\n"),

    md("**32.** `pd.concat` three DataFrames vertically. Check that `ignore_index=True` resets the index."),
    code("# Problem 32\n"),

    md("**33.** Merge two DataFrames on two keys `(year, dept)` — validate `m:1`."),
    code("# Problem 33\n"),

    md("**34.** Use `cumsum` within groups: running total salary spend per department."),
    code("# Problem 34\n"),

    md("---\n## Part 4 · Reshaping, Time Series & Plotting (problems 35–45)\n"),

    md("**35.** `pivot_table`: rows=year, columns=dept, values=revenue, aggfunc=sum, margins=True."),
    code("# Problem 35\n"),

    md("**36.** `melt` a wide score table (one column per subject) into long format. Compute subject means."),
    code("# Problem 36\n"),

    md("**37.** `crosstab` of `dept × grade` with normalisation (row percentages)."),
    code("# Problem 37\n"),

    md("**38.** Parse and set a date column as DatetimeIndex. Slice by a single month."),
    code("# Problem 38\n"),

    md("**39.** Resample a daily time series to weekly mean and monthly sum."),
    code("# Problem 39\n"),

    md("**40.** Compute 7-day rolling mean and 7-day rolling standard deviation. Add both as columns."),
    code("# Problem 40\n"),

    md("**41.** Create lag-1 and lag-7 features using `shift`. Compute 7-day percent change."),
    code("# Problem 41\n"),

    md("**42.** Save a line chart of a time series to PNG. Ensure title, grid, and y-label are set."),
    code("# Problem 42\nimport matplotlib\nmatplotlib.use('Agg')\nimport matplotlib.pyplot as plt\n"),

    md("**43.** Plot salary distribution with histogram, KDE, and box plot — 3 subplots in one figure."),
    code("# Problem 43\n"),

    md("**44.** Bar chart of average salary by department, sorted descending, with data labels."),
    code("# Problem 44\n"),

    md("**45.** Benchmark: `apply(lambda x: ...)` vs `np.where(...)` on 500 000 rows. Print speedup."),
    code("# Problem 45\nimport time\n"),

    md("---\n## Part 5 · End-to-End Workflows (problems 46–52)\n"),

    md("**46.** Load the built-in Titanic dataset from a URL. Print shape, dtypes, and missing %."),
    code("# Problem 46\nurl = 'https://raw.githubusercontent.com/mwaskom/seaborn-data/master/titanic.csv'\n"),

    md("**47.** Titanic: fill `age` with median, `embarked` with mode, drop `cabin` (>70% missing)."),
    code("# Problem 47\n"),

    md("**48.** Titanic: survival rate by `sex` and `pclass` — groupby named aggregation."),
    code("# Problem 48\n"),

    md("**49.** Titanic: add `age_band` = pd.cut into Young/Adult/Senior. Survival rate by band."),
    code("# Problem 49\n"),

    md("**50.** Titanic: pivot_table — rows=pclass, columns=sex, values=survived, aggfunc=mean."),
    code("# Problem 50\n"),

    md("**51.** Build a full pipeline function `clean_titanic(df)` using method chaining."),
    code("# Problem 51\n"),

    md("**52.** *(Boss level)* Titanic EDA report function: shape, dtypes, missing%, describe, "
       "survival rates by group, and 4 plots — all in one call."),
    code("# Problem 52 — Boss level\n"),

    DIVIDER,

    # ── SOLUTIONS ─────────────────────────────────────────────────────────────
    md("<details>\n<summary>✅ <b>Click to reveal ALL solutions</b></summary>\n\n"
       "```python\n"
       "import pandas as pd, numpy as np, io, time\n"
       "import matplotlib; matplotlib.use('Agg')\n"
       "import matplotlib.pyplot as plt\n\n"
       "# ── 1 ─────────────────────────────────────\n"
       "temps = pd.Series([22,18,30,25,28], index=list('MTWRF'), name='temp')\n"
       "print(temps.max(), temps.min(), temps.idxmax())\n\n"
       "# ── 2 ─────────────────────────────────────\n"
       "df = pd.DataFrame({'product':['A','B','C','D','E','F'],\n"
       "                   'category':['Elec','Cloth','Elec','Food','Cloth','Food'],\n"
       "                   'price':[500,30,800,5,45,8],'stock':[10,50,0,200,30,100]})\n"
       "print(df.shape, df.dtypes)\n"
       "print(df.loc[df['stock'].idxmin(), 'product'])\n\n"
       "# ── 3 ─────────────────────────────────────\n"
       "a = pd.Series([1,2,3], index=[0,1,2]); b = pd.Series([10,20,30], index=[1,2,3])\n"
       "print(a.add(b, fill_value=0))\n\n"
       "# ── 4 ─────────────────────────────────────\n"
       "s = pd.Series(np.random.randint(0,11,100))\n"
       "print(s.value_counts()); print(s.mode()[0])\n\n"
       "# ── 5 ─────────────────────────────────────\n"
       "df['full_label'] = df['category'] + ': ' + df['product']\n\n"
       "# ── 6 ─────────────────────────────────────\n"
       "df.columns = df.columns.str.strip().str.lower().str.replace(r'[^a-z0-9]+','_',regex=True)\n\n"
       "# ── 7 ─────────────────────────────────────\n"
       "df = df.assign(revenue=df['price']*df['stock'], in_stock=df['stock']>0)\n\n"
       "# ── 8 ─────────────────────────────────────\n"
       "df = df.loc[:, df.nunique() > 1]\n\n"
       "# ── 9 ─────────────────────────────────────\n"
       "df2 = df.set_index('product')\n"
       "print(df2.loc[['A','C'], 'price'])\n"
       "df2 = df2.reset_index()\n\n"
       "# ── 10 ────────────────────────────────────\n"
       "df.loc[df['category']=='Elec','price'] *= 1.10\n\n"
       "# ── 11 ────────────────────────────────────\n"
       "df = df.sort_values(['category','price'], ascending=[True,False]).reset_index(drop=True)\n\n"
       "# ── 12 ────────────────────────────────────\n"
       "top3 = df.groupby('category', group_keys=False).apply(lambda g: g.nlargest(2,'price'))\n"
       "print(top3)\n\n"
       "# ── 13 ────────────────────────────────────\n"
       "csv_s='junk\\nname;score\\nAlice;88\\nBob;92'\n"
       "print(pd.read_csv(io.StringIO(csv_s), sep=';', skiprows=1, usecols=['name','score']))\n\n"
       "# ── 14 ────────────────────────────────────\n"
       "s14 = pd.Series(['70,000','50,000','80,000'])\n"
       "print(pd.to_numeric(s14.str.replace(',','',regex=False)))\n\n"
       "# ── 15 ────────────────────────────────────\n"
       "df15 = pd.DataFrame({'age':['25','30','22'],'joined':['15/01/2020','01/06/2019','20/03/2021']})\n"
       "df15['age'] = df15['age'].astype(int)\n"
       "df15['joined'] = pd.to_datetime(df15['joined'], dayfirst=True)\n"
       "print(df15.dtypes)\n\n"
       "# ── 16 ────────────────────────────────────\n"
       "s16 = pd.Series(['Eng','HR','Eng','Sales']*25000)\n"
       "print('before:', s16.memory_usage(deep=True))\n"
       "s16 = s16.astype('category')\n"
       "print('after:', s16.memory_usage(deep=True))\n\n"
       "# ── 17 ────────────────────────────────────\n"
       "def impute(df):\n"
       "    r = df.copy()\n"
       "    for c in r.columns:\n"
       "        if pd.api.types.is_numeric_dtype(r[c]):\n"
       "            r[c] = r[c].fillna(r[c].mean())\n"
       "        else:\n"
       "            m = r[c].mode()\n"
       "            r[c] = r[c].fillna(m[0] if len(m) else 'Unknown')\n"
       "    return r\n\n"
       "# ── 18 ────────────────────────────────────\n"
       "df18 = pd.DataFrame({'name':['A',None,'C'],'salary':[70000,None,80000]})\n"
       "print(df18[~(df18['name'].isna() & df18['salary'].isna())])\n\n"
       "# ── 19 ────────────────────────────────────\n"
       "s19 = pd.Series(['Alice (25)','Bob (30)','Cara (22)'])\n"
       "print(s19.str.extract(r'(?P<name>[A-Za-z]+)\\s*\\((?P<age>\\d+)\\)'))\n\n"
       "# ── 20 ────────────────────────────────────\n"
       "emails = pd.Series(['  ALICE@example.com  ','.bob@test.org.','Cara@DEV.IO'])\n"
       "print(emails.str.strip().str.lower().str.strip('.'))\n\n"
       "# ── 21 ────────────────────────────────────\n"
       "s21 = pd.Series(['1','2','abc','4','xyz'])\n"
       "coerced = pd.to_numeric(s21, errors='coerce')\n"
       "print('NaN count:', coerced.isna().sum())\n\n"
       "# ── 22 ────────────────────────────────────\n"
       "s22f = pd.Series(np.random.randn(100000))\n"
       "s22i = pd.Series(np.arange(100000))\n"
       "print(s22f.astype('float32').memory_usage() / s22f.memory_usage())\n"
       "print(s22i.astype('int16').memory_usage() / s22i.memory_usage())\n\n"
       "# ── 23 ────────────────────────────────────\n"
       "emp = pd.DataFrame({'dept':['Eng','HR','Eng','Sales','HR','Eng'],\n"
       "                    'name':['A','B','C','D','E','F'],\n"
       "                    'salary':[70000,50000,80000,60000,55000,72000]})\n"
       "print(emp.groupby('dept').agg(mean=('salary','mean'),max=('salary','max'),count=('name','count')))\n\n"
       "# ── 24 ────────────────────────────────────\n"
       "emp['dept_avg'] = emp.groupby('dept')['salary'].transform('mean')\n\n"
       "# ── 25 ────────────────────────────────────\n"
       "print(emp.groupby('dept').filter(lambda g: len(g) >= 3))\n\n"
       "# ── 26 ────────────────────────────────────\n"
       "print(emp.groupby('dept').agg(avg=('salary','mean'), top=('name','first')))\n\n"
       "# ── 27 ────────────────────────────────────\n"
       "print(emp.groupby('dept', group_keys=False).apply(lambda g: g.nlargest(2,'salary')))\n\n"
       "# ── 28 ────────────────────────────────────\n"
       "dpt = pd.DataFrame({'dept_id':[1,2,3],'dept':['Eng','HR','Sales']})\n"
       "emp2 = emp.assign(dept_id=[1,2,1,3,2,1])\n"
       "print(pd.merge(emp2, dpt, on='dept_id'))  # inner\n\n"
       "# ── 29 ────────────────────────────────────\n"
       "left=pd.DataFrame({'emp_id':[1,2,3],'name':['A','B','C']})\n"
       "right=pd.DataFrame({'employee_id':[2,3,4],'dept':['HR','Eng','Sales']})\n"
       "r=pd.merge(left,right,left_on='emp_id',right_on='employee_id').drop(columns='employee_id')\n"
       "print(r)\n\n"
       "# ── 30 ────────────────────────────────────\n"
       "out=pd.merge(left,right,left_on='emp_id',right_on='employee_id',how='outer',indicator=True)\n"
       "print(out['_merge'].value_counts())\n\n"
       "# ── 31 ────────────────────────────────────\n"
       "anti=out[out['_merge']=='left_only'].drop(columns=['employee_id','dept','_merge'])\n"
       "print(anti)\n\n"
       "# ── 32 ────────────────────────────────────\n"
       "d1=pd.DataFrame({'x':[1,2]}); d2=pd.DataFrame({'x':[3,4]}); d3=pd.DataFrame({'x':[5,6]})\n"
       "print(pd.concat([d1,d2,d3], ignore_index=True))\n\n"
       "# ── 33 ────────────────────────────────────\n"
       "budget=pd.DataFrame({'year':[2022,2022,2023],'dept':['Eng','HR','Eng'],'budget':[100,50,110]})\n"
       "hc    =pd.DataFrame({'year':[2022,2023],'dept':['Eng','Eng'],'headcount':[10,11]})\n"
       "print(pd.merge(budget,hc,on=['year','dept'],how='left',validate='m:1'))\n\n"
       "# ── 34 ────────────────────────────────────\n"
       "emp_s=emp.sort_values(['dept','name'])\n"
       "emp_s['cum_salary']=emp_s.groupby('dept')['salary'].cumsum()\n"
       "print(emp_s[['dept','name','salary','cum_salary']])\n\n"
       "# ── 35 ────────────────────────────────────\n"
       "sales_df=pd.DataFrame({'year':[2022]*3+[2023]*3,'dept':['Eng','HR','Sales']*2,'rev':[100,50,80,110,55,90]})\n"
       "print(pd.pivot_table(sales_df,values='rev',index='year',columns='dept',aggfunc='sum',margins=True))\n\n"
       "# ── 36 ────────────────────────────────────\n"
       "wide=pd.DataFrame({'name':['A','B','C'],'math':[80,90,70],'sci':[75,85,90],'eng':[88,72,68]})\n"
       "long=pd.melt(wide,id_vars='name',var_name='subject',value_name='score')\n"
       "print(long.groupby('subject')['score'].mean())\n\n"
       "# ── 37 ────────────────────────────────────\n"
       "df37=pd.DataFrame({'dept':['Eng','HR','Eng','Sales'],'grade':['A','B','A','C']})\n"
       "print(pd.crosstab(df37['dept'],df37['grade'],normalize='index').round(2))\n\n"
       "# ── 38 ────────────────────────────────────\n"
       "rng=pd.date_range('2024-01-01',periods=90,freq='D')\n"
       "ts=pd.Series(np.random.randn(90).cumsum()+100,index=rng)\n"
       "print(ts['2024-01'])\n\n"
       "# ── 39 ────────────────────────────────────\n"
       "print(ts.resample('W').mean().head())\n"
       "print(ts.resample('ME').sum().head())\n\n"
       "# ── 40 ────────────────────────────────────\n"
       "df40=ts.to_frame('price')\n"
       "df40['roll7_mean']=ts.rolling(7).mean()\n"
       "df40['roll7_std']=ts.rolling(7).std()\n"
       "print(df40.head(10))\n\n"
       "# ── 41 ────────────────────────────────────\n"
       "df41=ts.to_frame('price')\n"
       "df41['lag1']=ts.shift(1)\n"
       "df41['lag7']=ts.shift(7)\n"
       "df41['pct7']=ts.pct_change(7)\n"
       "print(df41.head(10))\n\n"
       "# ── 42 ────────────────────────────────────\n"
       "ax=ts.plot(figsize=(10,4),title='Daily Price',grid=True,ylabel='Price')\n"
       "ax.figure.savefig('ts_line.png',dpi=72); plt.close()\n\n"
       "# ── 43 ────────────────────────────────────\n"
       "salaries=pd.Series(np.random.normal(65000,15000,200))\n"
       "fig,axes=plt.subplots(1,3,figsize=(14,4))\n"
       "salaries.plot.hist(bins=20,ax=axes[0],title='Histogram',edgecolor='white')\n"
       "salaries.plot.kde(ax=axes[1],title='KDE')\n"
       "salaries.plot.box(ax=axes[2],title='Box')\n"
       "fig.tight_layout(); fig.savefig('salary_dist.png',dpi=72); plt.close()\n\n"
       "# ── 44 ────────────────────────────────────\n"
       "avg=emp.groupby('dept')['salary'].mean().sort_values(ascending=False)\n"
       "ax=avg.plot.bar(rot=0,figsize=(7,4),title='Avg Salary by Dept')\n"
       "for p in ax.patches: ax.annotate(f'{p.get_height():,.0f}',(p.get_x()+p.get_width()/2,p.get_height()),ha='center',va='bottom')\n"
       "ax.figure.savefig('dept_salary.png',dpi=72); plt.close()\n\n"
       "# ── 45 ────────────────────────────────────\n"
       "df45=pd.DataFrame({'x':np.random.randn(500_000)})\n"
       "t0=time.perf_counter(); df45['a']=df45['x'].apply(lambda x:'pos' if x>0 else 'neg'); t1=time.perf_counter()\n"
       "t2=time.perf_counter(); df45['b']=np.where(df45['x']>0,'pos','neg'); t3=time.perf_counter()\n"
       "print(f'apply:{t1-t0:.3f}s  where:{t3-t2:.3f}s  speedup:{((t1-t0)/(t3-t2)):.1f}x')\n\n"
       "# ── 46–52 — Titanic ──────────────────────\n"
       "url='https://raw.githubusercontent.com/mwaskom/seaborn-data/master/titanic.csv'\n"
       "try:\n"
       "    t=pd.read_csv(url)\n"
       "    print(t.shape,t.dtypes)\n"
       "    print((t.isna().mean()*100).round(1))\n\n"
       "    # 47\n"
       "    t['age']=t['age'].fillna(t['age'].median())\n"
       "    t['embarked']=t['embarked'].fillna(t['embarked'].mode()[0])\n"
       "    t=t.drop(columns=['cabin'])\n\n"
       "    # 48\n"
       "    print(t.groupby(['sex','pclass'])['survived'].agg(rate='mean',count='count'))\n\n"
       "    # 49\n"
       "    t['age_band']=pd.cut(t['age'],[0,18,60,120],labels=['Young','Adult','Senior'])\n"
       "    print(t.groupby('age_band',observed=True)['survived'].mean())\n\n"
       "    # 50\n"
       "    print(pd.pivot_table(t,values='survived',index='pclass',columns='sex',aggfunc='mean').round(2))\n\n"
       "    # 51\n"
       "    def clean_titanic(df):\n"
       "        return (df\n"
       "            .assign(age=lambda d: d['age'].fillna(d['age'].median()),\n"
       "                    embarked=lambda d: d['embarked'].fillna(d['embarked'].mode()[0]),\n"
       "                    age_band=lambda d: pd.cut(d['age'],[0,18,60,120],labels=['Young','Adult','Senior']))\n"
       "            .drop(columns=['cabin'],errors='ignore')\n"
       "            .reset_index(drop=True)\n"
       "        )\n"
       "    print(clean_titanic(pd.read_csv(url)).head(3))\n"
       "except Exception as e:\n"
       "    print('Network error:', e)\n"
       "```\n\n</details>\n"),

    DIVIDER,

    recap([
        "Series → DataFrame → Cleaning → Groupby → Merging → Reshaping → Time Series → Performance.",
        "Every lesson has been practised at least twice here.",
        "You are now a proficient pandas user — go build something real!",
    ]),

    md("---\n\n> **What's next?** Explore **NumPy** for numerical computing, "
       "**Matplotlib / Seaborn** for production visuals, or **scikit-learn** to put this data into models.\n"),
])

print("\nPandas Mega Practice (lesson 20) built in", ROOT.resolve())
