"""SQL notebooks Part 1 — lessons 00-07 (roadmap, SELECT, filtering, aggregations, JOINs, subqueries, CTEs, window functions)."""
from _sql_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, SETUP_CELL, ROOT,
)

# =============================================================================
# 00 — Roadmap
# =============================================================================
build_notebook("00_Roadmap.ipynb", [
    banner("00", "SQL Roadmap",
           "Your complete guide to mastering SQL — from SELECT to advanced analytics.",
           learn=[
               "Why SQL is essential for every data role",
               "Relational database concepts in 5 minutes",
               "Course map: 21 notebooks from basics to expert",
               "SQLite setup — run SQL right inside Jupyter",
               "Sample dataset: employees, orders, products",
           ]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Why SQL?",
        "SQL (Structured Query Language) is the **universal language of data**:  \n\n"
        "- **Every database** speaks SQL — MySQL, PostgreSQL, SQLite, SQL Server, Oracle, BigQuery\n"
        "- **Every data job** needs SQL — Data Analyst, Data Engineer, Data Scientist, Backend Dev\n"
        "- **Irreplaceable** for joining, aggregating, and querying structured data at any scale\n"
        "- **Timeless** — SQL has been the standard since 1986 and is still growing"),
    *example('''# See what tables we have
sql("SELECT name, type FROM sqlite_master WHERE type='table' ORDER BY name")'''),
    DIVIDER,

    section(2, "Relational database concepts",
        "| Concept | Definition | Example |\n"
        "|---------|------------|--------|\n"
        "| Table | Grid of rows and columns | `employees` |\n"
        "| Row / Record | One entry | Employee Alice |\n"
        "| Column / Field | One attribute | `salary` |\n"
        "| Primary Key | Unique row identifier | `emp_id` |\n"
        "| Foreign Key | Link to another table | `dept_id` references `departments` |\n"
        "| Schema | Structure definition | CREATE TABLE statements |\n"
        "| Query | Request for data | SELECT statement |"),
    *example('''# Inspect table schemas
sql("SELECT sql FROM sqlite_master WHERE type='table' ORDER BY name")'''),
    DIVIDER,

    section(3, "Course map",
        "| # | Topic | Key Concepts |\n"
        "|---|-------|--------------|\n"
        "| 00 | Roadmap | Setup, concepts, sample data |\n"
        "| 01 | SELECT Basics | SELECT, FROM, WHERE, ORDER BY, LIMIT |\n"
        "| 02 | Filtering | BETWEEN, IN, LIKE, IS NULL, AND/OR |\n"
        "| 03 | Aggregations | COUNT, SUM, AVG, GROUP BY, HAVING |\n"
        "| 04 | JOINs | INNER, LEFT, RIGHT, FULL, SELF JOIN |\n"
        "| 05 | Subqueries | Scalar, correlated, EXISTS |\n"
        "| 06 | CTEs & Views | WITH, recursive CTE, CREATE VIEW |\n"
        "| 07 | Window Functions | ROW_NUMBER, RANK, LAG, LEAD |\n"
        "| 08 | String Functions | UPPER, SUBSTR, REPLACE, LIKE |\n"
        "| 09 | Date & Time | strftime, JULIANDAY, date math |\n"
        "| 10 | NULL & CASE | COALESCE, NULLIF, CASE WHEN |\n"
        "| 11 | Database Design | Normalization, DDL, constraints |\n"
        "| 12 | Indexes | B-tree, EXPLAIN, covering index |\n"
        "| 13 | Transactions | ACID, COMMIT, ROLLBACK, SAVEPOINT |\n"
        "| 14 | Adv. Aggregations | Conditional aggregation, pivot |\n"
        "| 15 | Set Operations | UNION, INTERSECT, EXCEPT |\n"
        "| 16 | Query Optimization | Execution plans, rewrites |\n"
        "| 17 | Pivot & Reporting | CASE pivot, cross-tab |\n"
        "| 18 | Analytical SQL | Running totals, moving avg, gaps |\n"
        "| 19 | Interview Patterns | Top-N, duplicates, ranking |\n"
        "| 20 | Mega Practice | Real-world challenges |"),
    *example('''# Explore sample data
print("=== departments ===")
sql("SELECT * FROM departments")
print()
print("=== employees (first 5) ===")
sql("SELECT * FROM employees LIMIT 5")
print()
print("=== orders (first 5) ===")
sql("SELECT * FROM orders LIMIT 5")'''),
    DIVIDER,

    section(4, "SQL execution order",
        "SQL clauses are written in this order but **executed** differently:  \n\n"
        "**Written**: SELECT → FROM → JOIN → WHERE → GROUP BY → HAVING → ORDER BY → LIMIT  \n\n"
        "**Executed**: FROM → JOIN → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT  \n\n"
        "This matters! You can't use a SELECT alias in a WHERE clause (alias doesn't exist yet)."),
    *example('''# Execution order demo — this works:
sql("""
SELECT dept_id, AVG(salary) AS avg_sal
FROM employees
WHERE salary > 60000
GROUP BY dept_id
HAVING avg_sal > 70000
ORDER BY avg_sal DESC
""")

# This would FAIL (alias in WHERE):
# sql("SELECT salary * 1.1 AS new_sal FROM employees WHERE new_sal > 100000")
# Use: WHERE salary * 1.1 > 100000  (repeat the expression)
print()
print("Note: aliases created in SELECT are NOT available in WHERE or GROUP BY")
print("But ARE available in ORDER BY (SQLite extension) and HAVING")'''),

    tricks([
        "Run `sql(\"SELECT sql FROM sqlite_master WHERE type='table'\")` to see all schemas.",
        "SQLite uses TEXT for dates — store as 'YYYY-MM-DD' for correct ordering.",
        "All examples run in-memory (`:memory:`) — reset anytime by re-running the setup cell.",
        "SQL is case-insensitive for keywords — `select` = `SELECT`. Convention: UPPERCASE keywords.",
        "Use `--` for single-line comments and `/* */` for multi-line comments in SQL.",
    ]),

    facts([
        "SQL was invented at IBM by Donald Chamberlin and Raymond Boyce in the early 1970s.",
        "SQLite is the most widely deployed database engine in the world — every iPhone, Android, and browser uses it.",
        "PostgreSQL is consistently ranked the most loved database by developers (Stack Overflow survey).",
        "BigQuery, Snowflake, Redshift — all cloud data warehouses speak SQL.",
    ]),

    pitfalls([
        "SQL execution order: WHERE filters rows BEFORE GROUP BY — can't filter aggregate results with WHERE.",
        "NULL is not equal to anything, including itself — use `IS NULL` not `= NULL`.",
        "Aggregate functions ignore NULL values — COUNT(*) includes NULLs, COUNT(col) excludes them.",
        "Forgetting `GROUP BY` when using aggregate functions with non-aggregated columns.",
    ]),

    *practice(
        warmup=[
            "Run `SELECT * FROM products` and count how many products exist.",
            "Show all unique status values in the orders table.",
        ],
        core=[
            "List all tables and their row counts using sqlite_master and COUNT(*).",
            "Show the schema (CREATE TABLE statement) for the employees table.",
        ],
        challenge=[
            "Find the total value of all products in stock (price * stock) for each category.",
        ],
    ),
    solutions("""
# Row counts
for t in ['departments','employees','products','customers','orders']:
    sql(f"SELECT '{t}' AS tbl, COUNT(*) AS rows FROM {t}")

# Unique order statuses
sql("SELECT DISTINCT status FROM orders ORDER BY status")

# Inventory value by category
sql('''
    SELECT category, SUM(price * stock) AS total_value
    FROM products
    GROUP BY category
    ORDER BY total_value DESC
''')
"""),

    quiz([
        ("What does SQL stand for?", "Structured Query Language — the standard language for relational databases."),
        ("In what order does SQL execute clauses?", "FROM → JOIN → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT. Written order starts with SELECT."),
        ("Difference between a row and a column?", "Row (record): one complete entry (one employee). Column (field): one attribute across all rows (salary of all employees)."),
        ("What is a primary key?", "A column (or combination) that uniquely identifies each row — no duplicates, no NULLs."),
    ]),

    recap([
        "SQL is universal — works across all major databases with minor syntax differences.",
        "Execution order: FROM→WHERE→GROUP BY→HAVING→SELECT→ORDER BY — not written order.",
        "Sample DB: departments, employees, products, customers, orders — used throughout.",
        "SQLite runs in-memory in Python — no setup needed, just `import sqlite3`.",
    ]),

    next_lesson("01", "SELECT Basics"),
])


# =============================================================================
# 01 — SELECT Basics
# =============================================================================
build_notebook("01_SELECT_Basics.ipynb", [
    banner("01", "SELECT Basics",
           "The foundation of every SQL query — retrieve, filter, sort, and limit data.",
           learn=[
               "SELECT columns and expressions",
               "WHERE clause — filter rows",
               "ORDER BY — sort results",
               "LIMIT and OFFSET — paginate",
               "DISTINCT — remove duplicates",
               "Column aliases with AS",
           ],
           prereq=["Roadmap"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "SELECT and FROM",
        "Every query starts with **SELECT** (what to retrieve) and **FROM** (where to get it)."),
    *example('''# Select all columns
sql("SELECT * FROM employees")'''),
    *example('''# Select specific columns — more readable, faster on large tables
sql("""
SELECT first_name, last_name, salary
FROM employees
""")'''),
    *example('''# Column aliases with AS — rename output columns
sql("""
SELECT
    first_name || ' ' || last_name  AS full_name,
    salary,
    salary / 12.0                   AS monthly_pay,
    dept_id
FROM employees
LIMIT 6
""")'''),
    DIVIDER,

    section(2, "WHERE — filter rows",
        "**WHERE** keeps only rows where the condition is TRUE.  \n"
        "Basic operators: `=`, `!=` or `<>`, `<`, `>`, `<=`, `>=`"),
    *example('''# Single condition
sql("""
SELECT first_name, last_name, salary, dept_id
FROM employees
WHERE dept_id = 1
""")'''),
    *example('''# Multiple conditions with AND / OR
sql("""
SELECT first_name, salary, dept_id
FROM employees
WHERE dept_id = 1 AND salary > 88000
""")'''),
    *example('''# NOT to negate a condition
sql("""
SELECT first_name, salary, dept_id
FROM employees
WHERE NOT dept_id = 3
ORDER BY dept_id
""")'''),
    DIVIDER,

    section(3, "ORDER BY — sort results",
        "Sort by one or more columns. Default is **ASC** (ascending). Use **DESC** for descending."),
    *example('''# Sort single column descending
sql("""
SELECT first_name, last_name, salary
FROM employees
ORDER BY salary DESC
""")'''),
    *example('''# Multi-column sort: primary sort + tiebreaker
sql("""
SELECT first_name, dept_id, salary
FROM employees
ORDER BY dept_id ASC, salary DESC
""")'''),
    DIVIDER,

    section(4, "LIMIT and OFFSET",
        "Restrict the number of rows returned.  \n"
        "`LIMIT n` — return first n rows.  `OFFSET k` — skip first k rows (for pagination)."),
    *example('''# Top 5 highest paid employees
sql("""
SELECT first_name, last_name, salary
FROM employees
ORDER BY salary DESC
LIMIT 5
""")'''),
    *example('''# Pagination: page 2 (rows 6-10 of salary ranking)
sql("""
SELECT first_name, salary
FROM employees
ORDER BY salary DESC
LIMIT 5 OFFSET 5
""")'''),
    DIVIDER,

    section(5, "DISTINCT — remove duplicates",
        "**DISTINCT** returns only unique combinations of the selected columns."),
    *example('''# How many unique departments have employees?
sql("SELECT DISTINCT dept_id FROM employees ORDER BY dept_id")
print()

# Distinct combinations
sql("SELECT DISTINCT dept_id, manager_id FROM employees ORDER BY dept_id")
print()

# COUNT with DISTINCT
sql("SELECT COUNT(DISTINCT dept_id) AS unique_depts FROM employees")'''),

    tricks([
        "`SELECT *` is handy for exploration but bad in production — always name columns explicitly.",
        "Use `||` in SQLite for string concatenation: `first_name || ' ' || last_name`.",
        "`ORDER BY 1, 2` refers to 1st and 2nd columns in the SELECT list — convenient shorthand.",
        "LIMIT without ORDER BY returns arbitrary rows — always ORDER BY before LIMIT for predictable results.",
        "`SELECT DISTINCT` on multiple columns finds unique combinations, not just distinct values per column.",
    ]),

    facts([
        "SQL's SELECT predates Excel by about 10 years (SQL: 1974, Excel: 1985).",
        "A typical OLAP query on a columnar database reads millions of rows per second.",
        "The most common SQL query is SELECT * FROM table — still runs on billion-row datasets with the right indexes.",
        "SQLite is so embedded that Boeing uses it in flight systems.",
    ]),

    pitfalls([
        "ORDER BY is non-deterministic without a tiebreaker — same query may return different row order.",
        "`SELECT DISTINCT col1, col2` is NOT the same as `SELECT DISTINCT col1` — it's DISTINCT on the pair.",
        "String comparison in SQL is case-sensitive by default in most databases (SQLite: case-insensitive for ASCII).",
        "OFFSET is expensive on large tables — database must scan and discard the first k rows every time.",
    ]),

    *practice(
        warmup=[
            "Select all products with their name, category, and price.",
            "List all employees sorted by hire_date (oldest first).",
            "Show the top 3 most expensive products.",
        ],
        core=[
            "List employees in department 1 earning more than 85000, sorted by salary descending.",
            "Show each unique country from the customers table.",
            "Find employees hired after '2020-01-01', showing full_name (first + last) and hire_date.",
            "Select the 3rd and 4th most expensive products using LIMIT and OFFSET.",
        ],
        challenge=[
            "Show employees with a 10% salary raise, labelled as new_salary, for dept_id 1 only.",
            "Rank products by price within each category (use ORDER BY category, price DESC).",
        ],
    ),
    solutions("""
# Products sorted
sql("SELECT product_name, category, price FROM products ORDER BY category, price DESC")

# Employees hired after 2020
sql('''
    SELECT first_name || ' ' || last_name AS full_name, hire_date
    FROM employees
    WHERE hire_date > '2020-01-01'
    ORDER BY hire_date
''')

# Dept 1 high earners
sql('''
    SELECT first_name, last_name, salary
    FROM employees
    WHERE dept_id = 1 AND salary > 85000
    ORDER BY salary DESC
''')

# 3rd and 4th most expensive products
sql("SELECT product_name, price FROM products ORDER BY price DESC LIMIT 2 OFFSET 2")

# 10% raise for dept 1
sql('''
    SELECT first_name, salary, ROUND(salary * 1.1, 2) AS new_salary
    FROM employees
    WHERE dept_id = 1
    ORDER BY new_salary DESC
''')
"""),

    quiz([
        ("Difference between WHERE and HAVING?", "WHERE filters individual rows before grouping. HAVING filters groups after GROUP BY. You can't use aggregate functions in WHERE."),
        ("What does SELECT DISTINCT do?", "Returns only unique combinations of the selected columns — removes duplicate rows from the result set."),
        ("Why add ORDER BY before LIMIT?", "Without ORDER BY, SQL can return any rows in any order. LIMIT without ORDER BY gives unpredictable, non-reproducible results."),
        ("How to concatenate strings in SQLite?", "Use the || operator: `first_name || ' ' || last_name`. Most other DBs use CONCAT() or + operator."),
    ]),

    recap([
        "SELECT picks columns; FROM picks the table; WHERE filters rows.",
        "ORDER BY sorts — always specify ASC/DESC explicitly. Add tiebreaker for determinism.",
        "LIMIT n returns top n; LIMIT n OFFSET k skips k rows — useful for pagination.",
        "DISTINCT removes duplicate rows. Expensive — use only when needed.",
    ]),

    next_lesson("02", "Filtering Data"),
])


# =============================================================================
# 02 — Filtering Data
# =============================================================================
build_notebook("02_Filtering_Data.ipynb", [
    banner("02", "Filtering Data",
           "Master WHERE — BETWEEN, IN, LIKE, IS NULL, and logical operators.",
           learn=[
               "Comparison operators and BETWEEN",
               "IN and NOT IN — membership test",
               "LIKE and GLOB — pattern matching",
               "IS NULL and IS NOT NULL",
               "AND, OR, NOT — combining conditions",
               "Operator precedence rules",
           ],
           prereq=["SELECT Basics"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "BETWEEN — range filtering",
        "`BETWEEN a AND b` is inclusive on both ends — equivalent to `>= a AND <= b`.  \n"
        "Works for numbers, dates, and strings."),
    *example('''# Salary range
sql("""
SELECT first_name, salary
FROM employees
WHERE salary BETWEEN 60000 AND 80000
ORDER BY salary
""")'''),
    *example('''# Date range — dates stored as 'YYYY-MM-DD' text sort correctly
sql("""
SELECT first_name, hire_date
FROM employees
WHERE hire_date BETWEEN '2019-01-01' AND '2021-12-31'
ORDER BY hire_date
""")'''),
    DIVIDER,

    section(2, "IN — membership testing",
        "`IN (val1, val2, ...)` checks if a value is in a list.  \n"
        "Much cleaner than multiple OR conditions."),
    *example('''# Filter multiple departments
sql("""
SELECT first_name, dept_id, salary
FROM employees
WHERE dept_id IN (1, 5)
ORDER BY dept_id, salary DESC
""")'''),
    *example('''# NOT IN — exclude values
sql("""
SELECT product_name, category
FROM products
WHERE category NOT IN ('Electronics', 'Books')
ORDER BY category
""")'''),
    *example('''# IN with subquery — preview of subqueries
sql("""
SELECT first_name, salary
FROM employees
WHERE dept_id IN (
    SELECT dept_id FROM departments WHERE location = 'New York'
)
""")'''),
    DIVIDER,

    section(3, "LIKE — pattern matching",
        "**Wildcards**: `%` matches any sequence, `_` matches exactly one character."),
    *example('''# Names starting with 'J'
sql("SELECT name, city FROM customers WHERE name LIKE 'J%'")
print()

# Names ending with 'son'
sql("SELECT first_name, last_name FROM employees WHERE last_name LIKE '%son'")
print()

# Second character is 'a'
sql("SELECT first_name FROM employees WHERE first_name LIKE '_a%'")
print()

# Email domain filter
sql("SELECT name, email FROM customers WHERE email LIKE '%@example.com'")'''),
    DIVIDER,

    section(4, "IS NULL — handling missing values",
        "NULL represents unknown/missing data. Use `IS NULL` or `IS NOT NULL` — never `= NULL`."),
    *example('''# Find employees with no manager (they are top-level)
sql("""
SELECT emp_id, first_name, last_name, manager_id
FROM employees
WHERE manager_id IS NULL
""")
print()

# Find employees WITH a manager
sql("""
SELECT first_name, manager_id
FROM employees
WHERE manager_id IS NOT NULL
ORDER BY manager_id
""")'''),
    DIVIDER,

    section(5, "AND, OR, NOT — logical operators",
        "**Precedence**: NOT > AND > OR.  \n"
        "Always use parentheses to make intent clear when mixing AND and OR."),
    *example('''# Precedence trap — parentheses matter!
# Intent: dept 1 employees OR dept 5 employees with salary > 70000
sql("""
SELECT first_name, dept_id, salary
FROM employees
WHERE dept_id = 1 OR (dept_id = 5 AND salary > 70000)
ORDER BY dept_id
""")
print()

# Without parentheses — WRONG result (AND binds tighter):
# dept_id = 1  OR  (dept_id = 5 AND salary > 70000)  — same here, but:
# "dept 1 OR 5 AND sal > 70000" parses as "dept 1" OR "(dept 5 with sal > 70000)"
# If you wrote: WHERE dept_id = 1 OR dept_id = 5 AND salary > 70000
# The AND is evaluated first: dept_id = 5 AND salary > 70000
# Then OR: dept_id = 1 OR (above)

# Complex filter — use parentheses liberally
sql("""
SELECT first_name, dept_id, salary, hire_date
FROM employees
WHERE (dept_id IN (1, 2) OR salary > 85000)
  AND hire_date >= '2019-01-01'
ORDER BY salary DESC
""")'''),

    tricks([
        "BETWEEN is inclusive — `BETWEEN 60000 AND 80000` includes 60000 and 80000.",
        "NULL comparisons: `NULL = NULL` is FALSE in SQL — always use `IS NULL`.",
        "`NOT IN` returns no rows if the list contains any NULL — use `NOT EXISTS` instead.",
        "LIKE is case-insensitive in SQLite but case-sensitive in PostgreSQL/MySQL by default.",
        "Always wrap OR conditions in parentheses — AND has higher precedence than OR.",
    ]),

    facts([
        "NULL was introduced by Edgar Codd in 1975 — it represents 'unknown', not zero or empty string.",
        "A column with `NOT NULL` constraint can never store NULL — data integrity at the DB level.",
        "PostgreSQL has full regex support with `~` and `SIMILAR TO` — LIKE is just a subset.",
        "Google BigQuery processes 20+ petabytes of data per day using SQL-compatible queries.",
    ]),

    pitfalls([
        "`= NULL` always returns NULL (unknown) — rows are NOT returned. Use `IS NULL`.",
        "`NOT IN (1, 2, NULL)` returns no rows — any NULL makes the whole NOT IN false.",
        "LIKE '%pattern%' cannot use an index — full table scan. For large tables, use full-text search.",
        "OR conditions prevent some index usage — consider UNION for better performance.",
    ]),

    *practice(
        warmup=[
            "Find all products priced between $20 and $100.",
            "Find customers from USA or Canada.",
            "Find orders with status 'pending' or 'shipped'.",
        ],
        core=[
            "Find employees in departments 2, 3, or 4 with salary > 60000.",
            "Find products whose name contains 'Book' or 'Guide'.",
            "Find all employees hired between 2018 and 2020 who have a manager.",
            "Find customers NOT from USA, UK, or Canada.",
        ],
        challenge=[
            "Find employees whose first name starts with a vowel (A, E, I, O, U).",
            "Find orders placed in Q1 2023 (Jan-Mar) for products priced over $100.",
        ],
    ),
    solutions("""
# Products $20-$100
sql("SELECT product_name, price FROM products WHERE price BETWEEN 20 AND 100 ORDER BY price")

# Employees dept 2,3,4 with salary > 60k
sql('''
    SELECT first_name, dept_id, salary
    FROM employees
    WHERE dept_id IN (2,3,4) AND salary > 60000
    ORDER BY dept_id, salary DESC
''')

# Employees with vowel first names
sql('''
    SELECT first_name FROM employees
    WHERE first_name LIKE 'A%' OR first_name LIKE 'E%'
       OR first_name LIKE 'I%' OR first_name LIKE 'O%'
       OR first_name LIKE 'U%'
    ORDER BY first_name
''')

# Q1 2023 orders for expensive products
sql('''
    SELECT o.order_id, o.order_date, o.product_id, p.price
    FROM orders o JOIN products p ON o.product_id = p.product_id
    WHERE o.order_date BETWEEN '2023-01-01' AND '2023-03-31'
      AND p.price > 100
    ORDER BY o.order_date
''')
"""),

    quiz([
        ("Is BETWEEN inclusive or exclusive?", "Inclusive on both ends. `BETWEEN 10 AND 20` = `>= 10 AND <= 20`. Both 10 and 20 are included."),
        ("Why does NOT IN fail with NULLs in the list?", "NOT IN uses != comparisons. `x != NULL` evaluates to NULL (unknown), not TRUE. If any value in the list is NULL, NOT IN returns no rows."),
        ("LIKE wildcards: % vs _?", "% matches zero or more characters. _ matches exactly one character. `'J%'` = starts with J; `'J_n'` = J + any char + n (e.g. Jan, Jon)."),
        ("AND vs OR precedence?", "AND has higher precedence than OR. `A OR B AND C` = `A OR (B AND C)`. Always use parentheses to be explicit."),
    ]),

    recap([
        "BETWEEN a AND b: inclusive range for numbers, dates, and strings.",
        "IN (list): membership test — cleaner than multiple OR conditions.",
        "LIKE: `%` = any chars, `_` = one char. Case-insensitive in SQLite.",
        "NULL: always use IS NULL / IS NOT NULL. Avoid `= NULL` or `IN (... NULL ...)` with NOT.",
    ]),

    next_lesson("03", "Aggregations"),
])


# =============================================================================
# 03 — Aggregations
# =============================================================================
build_notebook("03_Aggregations.ipynb", [
    banner("03", "Aggregations",
           "Summarise data — COUNT, SUM, AVG, GROUP BY, HAVING.",
           learn=[
               "Aggregate functions: COUNT, SUM, AVG, MIN, MAX",
               "GROUP BY — summarise by category",
               "HAVING — filter groups",
               "Combining aggregates with CASE",
               "COUNT(*) vs COUNT(column)",
               "Multiple aggregate functions in one query",
           ],
           prereq=["Filtering Data"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Aggregate functions",
        "Aggregate functions collapse multiple rows into a single value.  \n\n"
        "| Function | Returns | NULL behaviour |\n"
        "|----------|---------|----------------|\n"
        "| COUNT(*) | Row count incl. NULLs | Always counts |\n"
        "| COUNT(col) | Non-NULL count | Ignores NULL |\n"
        "| SUM(col) | Total | Ignores NULL |\n"
        "| AVG(col) | Mean | Ignores NULL |\n"
        "| MIN(col) | Smallest | Ignores NULL |\n"
        "| MAX(col) | Largest | Ignores NULL |"),
    *example('''# Basic aggregates on the whole table
sql("""
SELECT
    COUNT(*)                   AS total_employees,
    COUNT(manager_id)          AS has_manager,
    ROUND(AVG(salary), 2)      AS avg_salary,
    MIN(salary)                AS min_salary,
    MAX(salary)                AS max_salary,
    SUM(salary)                AS payroll
FROM employees
""")'''),
    DIVIDER,

    section(2, "GROUP BY — summarise by category",
        "`GROUP BY col` splits rows into groups, then applies aggregates to each group."),
    *example('''# Salary stats per department
sql("""
SELECT
    dept_id,
    COUNT(*)               AS headcount,
    ROUND(AVG(salary), 0)  AS avg_salary,
    MAX(salary)            AS top_salary,
    SUM(salary)            AS dept_payroll
FROM employees
GROUP BY dept_id
ORDER BY avg_salary DESC
""")'''),
    *example('''# Group by multiple columns
sql("""
SELECT
    category,
    COUNT(*)               AS products,
    ROUND(AVG(price), 2)   AS avg_price,
    SUM(stock)             AS total_stock
FROM products
GROUP BY category
ORDER BY avg_price DESC
""")'''),
    *example('''# Orders by status and month
sql("""
SELECT
    status,
    SUBSTR(order_date, 1, 7) AS month,
    COUNT(*)                 AS order_count
FROM orders
GROUP BY status, SUBSTR(order_date, 1, 7)
ORDER BY month, status
""")'''),
    DIVIDER,

    section(3, "HAVING — filter groups",
        "`HAVING` filters AFTER aggregation. Use WHERE for row-level filters, HAVING for group-level."),
    *example('''# Departments with more than 2 employees
sql("""
SELECT dept_id, COUNT(*) AS headcount
FROM employees
GROUP BY dept_id
HAVING headcount > 2
ORDER BY headcount DESC
""")'''),
    *example('''# WHERE + GROUP BY + HAVING together
sql("""
SELECT
    dept_id,
    AVG(salary) AS avg_salary
FROM employees
WHERE hire_date >= '2018-01-01'
GROUP BY dept_id
HAVING avg_salary > 60000
ORDER BY avg_salary DESC
""")'''),
    DIVIDER,

    section(4, "Conditional aggregation",
        "Use `SUM(CASE WHEN ... END)` or `COUNT(CASE WHEN ... END)` to aggregate subsets."),
    *example('''# Order summary: count by status in one row per month
sql("""
SELECT
    SUBSTR(order_date,1,7)               AS month,
    COUNT(*)                             AS total,
    SUM(CASE WHEN status='completed' THEN 1 ELSE 0 END) AS completed,
    SUM(CASE WHEN status='shipped'   THEN 1 ELSE 0 END) AS shipped,
    SUM(CASE WHEN status='pending'   THEN 1 ELSE 0 END) AS pending
FROM orders
GROUP BY month
ORDER BY month
""")'''),
    *example('''# Revenue by product category
sql("""
SELECT
    p.category,
    COUNT(o.order_id)                            AS total_orders,
    SUM(o.quantity)                              AS units_sold,
    ROUND(SUM(o.quantity * p.price), 2)          AS revenue
FROM orders o
JOIN products p ON o.product_id = p.product_id
GROUP BY p.category
ORDER BY revenue DESC
""")'''),

    tricks([
        "Use `ROUND(AVG(col), 2)` to avoid ugly floating-point output.",
        "`COUNT(DISTINCT col)` counts unique non-NULL values — useful for cardinality.",
        "`SUM(CASE WHEN cond THEN 1 ELSE 0 END)` = conditional count (works in all databases).",
        "Columns in SELECT without an aggregate must be in GROUP BY — else error (or random in SQLite).",
        "`GROUP BY 1, 2` refers to 1st and 2nd SELECT columns — shorthand for complex expressions.",
    ]),

    facts([
        "The SQL `HAVING` clause was added specifically because WHERE can't reference aggregates.",
        "AVG(col) ignores NULLs — so it's the average of non-NULL values, which can be misleading.",
        "COUNT(*) is always fast — many databases optimise it to read metadata, not scan all rows.",
        "PostgreSQL supports `FILTER (WHERE cond)` on aggregate functions — e.g. `COUNT(*) FILTER (WHERE status='active')`.",
    ]),

    pitfalls([
        "Non-aggregated columns in SELECT not in GROUP BY — undefined behaviour (error in strict databases).",
        "AVG(col) vs SUM(col)/COUNT(*) differ when col has NULLs — AVG ignores NULLs, division includes them.",
        "Using HAVING instead of WHERE for row filters — HAVING is evaluated after GROUP BY (slower).",
        "GROUP BY on a high-cardinality column (like email) produces one group per row — probably not what you want.",
    ]),

    *practice(
        warmup=[
            "Count the total number of orders.",
            "Find the average price of products in each category.",
            "Find the most expensive product in each category.",
        ],
        core=[
            "Show total revenue per customer (quantity * price), sorted descending.",
            "Find departments where the average salary exceeds 70000.",
            "Count orders by status — show completed, shipped, and pending counts.",
            "Find the month with the most orders.",
        ],
        challenge=[
            "Show each department's headcount, average salary, and the percentage of employees earning above 70000.",
            "Find the top 2 products by revenue in each category using conditional aggregation.",
        ],
    ),
    solutions("""
# Total revenue per customer
sql('''
    SELECT c.name, ROUND(SUM(o.quantity * p.price), 2) AS revenue
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    JOIN products p  ON o.product_id  = p.product_id
    GROUP BY c.customer_id, c.name
    ORDER BY revenue DESC
''')

# Departments avg salary > 70000
sql('''
    SELECT dept_id, ROUND(AVG(salary), 0) AS avg_salary
    FROM employees
    GROUP BY dept_id
    HAVING avg_salary > 70000
    ORDER BY avg_salary DESC
''')

# Department high-earner percentage
sql('''
    SELECT
        dept_id,
        COUNT(*) AS headcount,
        ROUND(AVG(salary), 0) AS avg_salary,
        ROUND(100.0 * SUM(CASE WHEN salary > 70000 THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_above_70k
    FROM employees
    GROUP BY dept_id
    ORDER BY dept_id
''')
"""),

    quiz([
        ("COUNT(*) vs COUNT(col)?", "COUNT(*) counts all rows including NULLs. COUNT(col) counts only non-NULL values in that column."),
        ("Can you use WHERE with aggregate functions?", "No — WHERE filters rows before grouping, so aggregates don't exist yet. Use HAVING to filter after aggregation."),
        ("What columns must be in GROUP BY?", "All columns in SELECT that are NOT inside an aggregate function must appear in GROUP BY (strict SQL). SQLite is lenient but other databases enforce this."),
        ("How to count only rows matching a condition?", "SUM(CASE WHEN condition THEN 1 ELSE 0 END) — conditional aggregation. Alternatively: COUNT(*) FILTER (WHERE condition) in PostgreSQL."),
    ]),

    recap([
        "Aggregate functions collapse groups: COUNT, SUM, AVG, MIN, MAX — all ignore NULL except COUNT(*).",
        "GROUP BY splits rows into groups. Columns not in an aggregate must be in GROUP BY.",
        "WHERE filters rows first; HAVING filters groups after aggregation.",
        "Conditional aggregation: `SUM(CASE WHEN ... END)` pivots categories into columns.",
    ]),

    next_lesson("04", "JOINs"),
])


# =============================================================================
# 04 — JOINs
# =============================================================================
build_notebook("04_JOINs.ipynb", [
    banner("04", "JOINs",
           "Combine data from multiple tables — the most powerful SQL concept.",
           learn=[
               "INNER JOIN — matching rows only",
               "LEFT JOIN — all left rows, matched right",
               "RIGHT JOIN and FULL OUTER JOIN",
               "CROSS JOIN — cartesian product",
               "SELF JOIN — join a table to itself",
               "Multi-table joins and join conditions",
           ],
           prereq=["Aggregations"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "INNER JOIN — only matching rows",
        "`INNER JOIN` returns rows where the join condition matches in BOTH tables."),
    *example('''# Join employees with their department name
sql("""
SELECT
    e.first_name,
    e.last_name,
    d.dept_name,
    d.location,
    e.salary
FROM employees e
INNER JOIN departments d ON e.dept_id = d.dept_id
ORDER BY d.dept_name, e.salary DESC
""")'''),
    *example('''# Three-table join: orders + customers + products
sql("""
SELECT
    c.name          AS customer,
    p.product_name,
    o.quantity,
    o.order_date,
    ROUND(o.quantity * p.price, 2) AS line_total
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN products  p ON o.product_id  = p.product_id
ORDER BY o.order_date
LIMIT 8
""")'''),
    DIVIDER,

    section(2, "LEFT JOIN — all left rows",
        "`LEFT JOIN` returns ALL rows from the left table, plus matching rows from the right.  \n"
        "Non-matching right rows become NULL."),
    *example('''# Show all departments, even if they have no employees
# (All our depts have employees, so let's see which products have no orders)
sql("""
SELECT
    p.product_name,
    p.category,
    COUNT(o.order_id) AS times_ordered
FROM products p
LEFT JOIN orders o ON p.product_id = o.product_id
GROUP BY p.product_id, p.product_name, p.category
ORDER BY times_ordered DESC
""")'''),
    *example('''# Find records with NO match — the "anti-join" pattern
sql("""
SELECT p.product_name, p.category
FROM products p
LEFT JOIN orders o ON p.product_id = o.product_id
WHERE o.order_id IS NULL
""")'''),
    DIVIDER,

    section(3, "RIGHT JOIN and FULL OUTER JOIN",
        "SQLite doesn't support RIGHT JOIN or FULL OUTER JOIN natively.  \n"
        "Simulate with LEFT JOIN + UNION ALL."),
    *example('''# Simulate FULL OUTER JOIN using UNION ALL
sql("""
SELECT c.name, o.order_id, o.order_date
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id
UNION ALL
SELECT c.name, o.order_id, o.order_date
FROM orders o
LEFT JOIN customers c ON o.customer_id = c.customer_id
WHERE c.customer_id IS NULL
ORDER BY c.name
""")'''),
    DIVIDER,

    section(4, "SELF JOIN — join a table to itself",
        "Used for hierarchical data, comparing rows within the same table."),
    *example('''# Employee + manager name (self join on manager_id -> emp_id)
sql("""
SELECT
    e.emp_id,
    e.first_name || ' ' || e.last_name  AS employee,
    m.first_name || ' ' || m.last_name  AS manager
FROM employees e
LEFT JOIN employees m ON e.manager_id = m.emp_id
ORDER BY e.emp_id
""")'''),
    *example('''# Find employees earning more than their manager
sql("""
SELECT
    e.first_name AS employee,
    e.salary     AS emp_salary,
    m.first_name AS manager,
    m.salary     AS mgr_salary
FROM employees e
JOIN employees m ON e.manager_id = m.emp_id
WHERE e.salary > m.salary
""")'''),
    DIVIDER,

    section(5, "CROSS JOIN — cartesian product",
        "Returns every combination of rows from both tables. Use carefully — O(n*m) rows!"),
    *example('''# Cross join: every dept x every product category combination
sql("""
SELECT d.dept_name, p.category
FROM departments d
CROSS JOIN (SELECT DISTINCT category FROM products) p
ORDER BY d.dept_name, p.category
""")'''),

    tricks([
        "Use table aliases (e, d, o) — shorter and required when joining a table to itself.",
        "INNER JOIN = JOIN (the INNER keyword is optional).",
        "LEFT JOIN anti-join: `LEFT JOIN t2 ON ... WHERE t2.pk IS NULL` — find rows with no match.",
        "For best performance: join on indexed columns (primary/foreign keys).",
        "Join order matters for readability — start with the most important table (usually the 'fact' table).",
    ]),

    facts([
        "INNER JOIN was part of original SQL-86. It's the most common join type — ~70% of all joins.",
        "LEFT JOIN is the second most common — used whenever 'all rows from one side' is needed.",
        "The term 'join' comes from relational algebra (Edgar Codd, 1970).",
        "Distributed databases like Spark do 'shuffle joins' — data is moved across nodes to align keys.",
    ]),

    pitfalls([
        "Joining on non-indexed columns is slow — always ensure foreign keys are indexed.",
        "Accidental cross join: `FROM a, b` without WHERE creates a cartesian product.",
        "LEFT JOIN with WHERE on right table kills the LEFT JOIN — moves to INNER JOIN behavior.",
        "Duplicate rows from JOINs: if the join key is not unique in the right table, you get duplicates.",
    ]),

    *practice(
        warmup=[
            "Show all employees with their department name.",
            "Show all orders with customer name and product name.",
        ],
        core=[
            "Find all customers who have never placed an order (LEFT JOIN + IS NULL).",
            "Show each employee's manager name using a self join.",
            "Show total revenue per department by joining employees, orders, and products.",
            "Find products that were ordered at least 3 times.",
        ],
        challenge=[
            "For each department, show the employee count and the name of the highest-paid employee.",
            "Find all pairs of employees in the same department (self join, avoid duplicates).",
        ],
    ),
    solutions("""
# Customers with no orders
sql('''
    SELECT c.name, c.country
    FROM customers c
    LEFT JOIN orders o ON c.customer_id = o.customer_id
    WHERE o.order_id IS NULL
''')

# Revenue per department
sql('''
    SELECT d.dept_name,
           ROUND(SUM(o.quantity * p.price), 2) AS revenue
    FROM employees e
    JOIN departments d ON e.dept_id = d.dept_id
    JOIN orders o      ON o.customer_id = e.emp_id
    JOIN products p    ON o.product_id  = p.product_id
    GROUP BY d.dept_name
    ORDER BY revenue DESC
''')

# Employee pairs in same department (no duplicates)
sql('''
    SELECT a.first_name AS emp1, b.first_name AS emp2, a.dept_id
    FROM employees a
    JOIN employees b ON a.dept_id = b.dept_id AND a.emp_id < b.emp_id
    ORDER BY a.dept_id, emp1
    LIMIT 10
''')
"""),

    quiz([
        ("INNER JOIN vs LEFT JOIN — key difference?", "INNER JOIN returns only rows with a match in both tables. LEFT JOIN returns ALL rows from the left table, with NULLs for unmatched right rows."),
        ("How to find rows with no match (anti-join)?", "LEFT JOIN the other table, then WHERE right_table.pk IS NULL. The NULL means no matching row was found."),
        ("What is a self join?", "Joining a table to itself using different aliases. Used for hierarchical data (employee → manager) or comparing rows within the same table."),
        ("What is a cartesian product?", "CROSS JOIN result — every row from table A paired with every row from table B. n rows × m rows = n*m rows. Useful for generating combinations."),
    ]),

    recap([
        "INNER JOIN: rows matching on both sides. LEFT JOIN: all left rows + NULL for unmatched right.",
        "Anti-join: LEFT JOIN + WHERE right.pk IS NULL — find rows with no corresponding entry.",
        "SELF JOIN: join table to itself with two aliases — great for hierarchy and comparisons.",
        "Always join on indexed columns (PK/FK) for performance.",
    ]),

    next_lesson("05", "Subqueries"),
])


# =============================================================================
# 05 — Subqueries
# =============================================================================
build_notebook("05_Subqueries.ipynb", [
    banner("05", "Subqueries",
           "Queries within queries — scalar, correlated, EXISTS, and inline views.",
           learn=[
               "Scalar subquery — returns one value",
               "Row and table subqueries — as a source",
               "Correlated subqueries — reference outer query",
               "EXISTS and NOT EXISTS",
               "Subquery vs JOIN performance",
               "Subquery in SELECT, FROM, and WHERE",
           ],
           prereq=["JOINs"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Scalar subquery — one value",
        "A subquery returning a single value can be used anywhere a value is expected."),
    *example('''# Compare each employee's salary to the company average
sql("""
SELECT
    first_name,
    salary,
    ROUND((SELECT AVG(salary) FROM employees), 0)  AS company_avg,
    ROUND(salary - (SELECT AVG(salary) FROM employees), 0) AS vs_avg
FROM employees
ORDER BY salary DESC
""")'''),
    *example('''# Find employees earning more than the average
sql("""
SELECT first_name, salary
FROM employees
WHERE salary > (SELECT AVG(salary) FROM employees)
ORDER BY salary DESC
""")'''),
    DIVIDER,

    section(2, "Table subquery — inline view",
        "A subquery in FROM acts as a derived (virtual) table."),
    *example('''# Dept averages, then filter on them
sql("""
SELECT dept_id, avg_salary
FROM (
    SELECT dept_id, ROUND(AVG(salary), 0) AS avg_salary
    FROM employees
    GROUP BY dept_id
) AS dept_stats
WHERE avg_salary > 70000
ORDER BY avg_salary DESC
""")'''),
    *example('''# Most recent order per customer
sql("""
SELECT c.name, latest.last_order, latest.status
FROM customers c
JOIN (
    SELECT customer_id,
           MAX(order_date) AS last_order,
           status
    FROM orders
    GROUP BY customer_id
) latest ON c.customer_id = latest.customer_id
ORDER BY latest.last_order DESC
""")'''),
    DIVIDER,

    section(3, "Correlated subquery",
        "References columns from the outer query — re-evaluated once per outer row.  \n"
        "Powerful but can be slow on large tables."),
    *example('''# Find employees earning more than the average salary of their OWN department
sql("""
SELECT e.first_name, e.dept_id, e.salary,
       (SELECT ROUND(AVG(e2.salary),0) FROM employees e2
        WHERE e2.dept_id = e.dept_id) AS dept_avg
FROM employees e
WHERE e.salary > (
    SELECT AVG(e2.salary) FROM employees e2
    WHERE e2.dept_id = e.dept_id
)
ORDER BY e.dept_id, e.salary DESC
""")'''),
    DIVIDER,

    section(4, "EXISTS and NOT EXISTS",
        "`EXISTS` returns TRUE if the subquery produces any rows — often faster than IN on large datasets."),
    *example('''# Customers who have placed at least one order
sql("""
SELECT c.name, c.country
FROM customers c
WHERE EXISTS (
    SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id
)
""")'''),
    *example('''# Products that have NEVER been ordered (NOT EXISTS)
sql("""
SELECT p.product_name, p.category
FROM products p
WHERE NOT EXISTS (
    SELECT 1 FROM orders o WHERE o.product_id = p.product_id
)
""")'''),
    *example('''# IN vs EXISTS — both give same result, EXISTS often faster
sql("""
SELECT name FROM customers
WHERE customer_id IN (
    SELECT DISTINCT customer_id FROM orders
    WHERE status = 'completed'
)
""")'''),

    tricks([
        "`SELECT 1 FROM ...` inside EXISTS — the value returned doesn't matter, only existence does.",
        "Correlated subquery in SELECT = computed column per row (like a formula in Excel).",
        "NOT EXISTS is safer than NOT IN when the subquery might return NULLs.",
        "Scalar subquery in WHERE re-runs for each outer row if correlated — index the subquery table.",
        "Use CTE (WITH clause) for readability instead of deeply nested subqueries.",
    ]),

    facts([
        "Subqueries were in SQL-86 from the start — one of SQL's most expressive features.",
        "Modern query optimizers often rewrite correlated subqueries as joins automatically.",
        "Google's BigQuery execution engine can push subqueries down to parallel workers.",
        "PostgreSQL's `LATERAL` keyword allows subqueries to reference outer query values in FROM clause.",
    ]),

    pitfalls([
        "Correlated subqueries run once per outer row — O(n*m) complexity. Use JOINs or CTEs instead.",
        "NOT IN vs NOT EXISTS: if subquery returns any NULL, NOT IN returns no rows. NOT EXISTS is null-safe.",
        "Scalar subquery returning more than one row causes a runtime error — ensure it returns one value.",
        "Subquery in FROM requires an alias in most databases (SQLite allows it without, others don't).",
    ]),

    *practice(
        warmup=[
            "Find all employees earning above the company-wide average salary.",
            "Find customers who have placed an order using EXISTS.",
        ],
        core=[
            "Find the most expensive product in each category using a correlated subquery.",
            "Find employees who earn more than the average salary in their department.",
            "List customers who have placed more than 2 orders.",
            "Find products whose price is above the average price of their category.",
        ],
        challenge=[
            "For each department, find the employee with the highest salary (using subquery, not window functions).",
            "Find the second highest salary in the company without using window functions.",
        ],
    ),
    solutions("""
# Most expensive per category
sql('''
    SELECT product_name, category, price
    FROM products p
    WHERE price = (
        SELECT MAX(price) FROM products p2
        WHERE p2.category = p.category
    )
    ORDER BY category
''')

# Customers with more than 2 orders
sql('''
    SELECT c.name, COUNT(o.order_id) AS orders
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    GROUP BY c.customer_id, c.name
    HAVING orders > 2
    ORDER BY orders DESC
''')

# Highest earner per dept
sql('''
    SELECT first_name, dept_id, salary
    FROM employees e
    WHERE salary = (
        SELECT MAX(salary) FROM employees e2
        WHERE e2.dept_id = e.dept_id
    )
    ORDER BY dept_id
''')

# Second highest salary
sql('''
    SELECT MAX(salary) AS second_highest
    FROM employees
    WHERE salary < (SELECT MAX(salary) FROM employees)
''')
"""),

    quiz([
        ("Scalar subquery — what must it return?", "Exactly one row and one column. If it returns 0 rows, the result is NULL. If it returns multiple rows, you get a runtime error."),
        ("EXISTS vs IN — when to prefer EXISTS?", "EXISTS is often faster when the subquery table is large and indexed. It short-circuits as soon as any row is found. NOT EXISTS is also null-safe unlike NOT IN."),
        ("Correlated vs uncorrelated subquery?", "Uncorrelated: evaluated once, result reused (like a constant). Correlated: references outer query columns, re-evaluated per outer row (expensive if not optimised)."),
        ("Can subqueries appear in SELECT?", "Yes — scalar subqueries in SELECT return one value per row. Often used for computed columns that require aggregation from another table."),
    ]),

    recap([
        "Scalar subquery: one value, usable anywhere — in SELECT, WHERE, or expressions.",
        "Table subquery (inline view): in FROM with alias — acts as a derived table.",
        "Correlated subquery: references outer query — powerful but potentially slow.",
        "EXISTS: returns TRUE/FALSE, null-safe, short-circuits — prefer over NOT IN for null safety.",
    ]),

    next_lesson("06", "CTEs and Views"),
])


# =============================================================================
# 06 — CTEs and Views
# =============================================================================
build_notebook("06_CTEs_Views.ipynb", [
    banner("06", "CTEs and Views",
           "WITH clause, chained CTEs, recursive CTEs, and CREATE VIEW.",
           learn=[
               "CTE (Common Table Expression) with WITH",
               "Multiple and chained CTEs",
               "Recursive CTE for hierarchical data",
               "CREATE VIEW — save a query as a virtual table",
               "CTE vs subquery vs view — when to use each",
           ],
           prereq=["Subqueries"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Basic CTE — WITH clause",
        "A CTE is a named, temporary result set. Improves readability over nested subqueries."),
    *example('''# Without CTE — hard to read
# With CTE — clear and maintainable
sql("""
WITH dept_stats AS (
    SELECT dept_id,
           ROUND(AVG(salary), 0) AS avg_salary,
           COUNT(*) AS headcount
    FROM employees
    GROUP BY dept_id
)
SELECT d.dept_name, ds.headcount, ds.avg_salary
FROM dept_stats ds
JOIN departments d ON ds.dept_id = d.dept_id
ORDER BY ds.avg_salary DESC
""")'''),
    DIVIDER,

    section(2, "Multiple and chained CTEs",
        "Chain multiple CTEs — each can reference earlier ones."),
    *example('''# Chain: high-value customers → their recent orders
sql("""
WITH customer_revenue AS (
    SELECT o.customer_id, SUM(o.quantity * p.price) AS total_spend
    FROM orders o
    JOIN products p ON o.product_id = p.product_id
    GROUP BY o.customer_id
),
high_value AS (
    SELECT customer_id FROM customer_revenue
    WHERE total_spend > 500
)
SELECT c.name, cr.total_spend
FROM customers c
JOIN customer_revenue cr ON c.customer_id = cr.customer_id
WHERE c.customer_id IN (SELECT customer_id FROM high_value)
ORDER BY cr.total_spend DESC
""")'''),
    DIVIDER,

    section(3, "Recursive CTE",
        "Recursive CTEs traverse hierarchies — org charts, file trees, bill of materials."),
    *example('''# Walk the employee reporting hierarchy
sql("""
WITH RECURSIVE org AS (
    -- anchor: start with top-level employees (no manager)
    SELECT emp_id, first_name, manager_id, 0 AS level,
           first_name AS path
    FROM employees
    WHERE manager_id IS NULL

    UNION ALL

    -- recursive: add each direct report
    SELECT e.emp_id, e.first_name, e.manager_id, o.level + 1,
           o.path || ' -> ' || e.first_name
    FROM employees e
    JOIN org o ON e.manager_id = o.emp_id
)
SELECT emp_id, '  ' || SUBSTR('          ', 1, level*2) || first_name AS name,
       level, path
FROM org
ORDER BY path
""")'''),
    DIVIDER,

    section(4, "CREATE VIEW",
        "A view is a stored query — acts as a virtual table. Simplifies complex queries."),
    *example('''# Create a view for employee details
conn.execute("""
CREATE VIEW IF NOT EXISTS v_employee_details AS
SELECT
    e.emp_id,
    e.first_name || ' ' || e.last_name AS full_name,
    d.dept_name,
    e.salary,
    e.hire_date,
    m.first_name || ' ' || m.last_name AS manager_name
FROM employees e
JOIN departments d ON e.dept_id = d.dept_id
LEFT JOIN employees m ON e.manager_id = m.emp_id
""")
conn.commit()

# Now use it like a table
sql("SELECT * FROM v_employee_details ORDER BY dept_name, salary DESC")'''),
    *example('''# Views appear in sqlite_master
sql("SELECT name FROM sqlite_master WHERE type='view'")
print()

# Query the view with additional filters
sql("""
SELECT full_name, salary, manager_name
FROM v_employee_details
WHERE dept_name = 'Engineering'
ORDER BY salary DESC
""")'''),

    tricks([
        "CTEs make complex queries readable — name each step meaningfully: `WITH orders_enriched AS ...`.",
        "Recursive CTE: must have an anchor (non-recursive base), UNION ALL, and a recursive part.",
        "Add a `level` counter to recursive CTEs to limit depth and prevent infinite loops.",
        "Views don't store data — they re-run the query each time. Use materialized views for performance.",
        "CTE vs temp table: CTEs are in-memory per query. Temp tables persist within a session.",
    ]),

    facts([
        "Recursive CTEs were standardised in SQL:1999 — they can express any computation a Turing machine can.",
        "PostgreSQL supports materialized CTEs (`WITH cte AS MATERIALIZED (...)`) — computed once, cached.",
        "Oracle calls CTEs 'factoring clauses' — the concept is identical.",
        "LinkedIn's entire social graph hierarchy is queried using recursive SQL at scale.",
    ]),

    pitfalls([
        "Recursive CTE without a termination condition will run forever — always limit depth or add a cycle check.",
        "CTEs in SQLite are not automatically cached — complex CTEs may be re-evaluated multiple times.",
        "Views don't improve performance by themselves — they just save the query text.",
        "Updating a view is only possible if it maps 1:1 to a table (no aggregates, no joins).",
    ]),

    *practice(
        warmup=[
            "Write a CTE that calculates total revenue per product, then select top 3.",
            "Create a view `v_order_summary` showing order_id, customer name, and total.",
        ],
        core=[
            "Use two CTEs: first get dept averages, then flag employees as above/below average.",
            "Recursive CTE: generate numbers 1 to 10 (anchor: 1, recursive: n+1 WHERE n < 10).",
            "Create a view `v_dept_summary` showing dept_name, headcount, and avg_salary.",
            "CTE to find customers who spent more in Q2 than Q1.",
        ],
        challenge=[
            "Recursive org chart: show all employees under a given manager with their level.",
            "Use multiple CTEs to compute month-over-month order count growth.",
        ],
    ),
    solutions("""
# Top 3 products by revenue
sql('''
    WITH product_revenue AS (
        SELECT p.product_name, ROUND(SUM(o.quantity * p.price),2) AS revenue
        FROM orders o JOIN products p ON o.product_id = p.product_id
        GROUP BY p.product_id, p.product_name
    )
    SELECT * FROM product_revenue ORDER BY revenue DESC LIMIT 3
''')

# Employees above/below dept average
sql('''
    WITH dept_avg AS (
        SELECT dept_id, AVG(salary) AS avg_sal FROM employees GROUP BY dept_id
    )
    SELECT e.first_name, e.salary, ROUND(da.avg_sal,0) AS dept_avg,
           CASE WHEN e.salary > da.avg_sal THEN 'above' ELSE 'below' END AS status
    FROM employees e JOIN dept_avg da ON e.dept_id = da.dept_id
    ORDER BY e.dept_id, e.salary DESC
''')

# Generate 1 to 10 recursively
sql('''
    WITH RECURSIVE nums AS (
        SELECT 1 AS n
        UNION ALL
        SELECT n + 1 FROM nums WHERE n < 10
    )
    SELECT * FROM nums
''')
"""),

    quiz([
        ("CTE vs subquery — key advantages of CTE?", "CTEs are named (reusable in same query), defined at the top (more readable), and support recursion. Subqueries are anonymous and can only be used once."),
        ("What is a recursive CTE?", "A CTE that references itself. Has two parts: anchor (base case, non-recursive) UNION ALL recursive part (references the CTE). Used for tree/graph traversal."),
        ("View vs table — difference?", "A view stores a query definition, not data. It's re-executed each time you query it. A table stores actual data. Views simplify queries but don't improve performance."),
        ("Can CTEs reference each other?", "Yes — multiple CTEs are defined with commas: `WITH cte1 AS (...), cte2 AS (... FROM cte1 ...)`. Later CTEs can reference earlier ones."),
    ]),

    recap([
        "CTE (WITH clause): named temporary result — improves readability over nested subqueries.",
        "Chain CTEs: comma-separate them, later CTEs can reference earlier ones.",
        "Recursive CTE: anchor UNION ALL recursive part — traverse hierarchies, generate sequences.",
        "CREATE VIEW: saved query acting as virtual table — reusable, no stored data.",
    ]),

    next_lesson("07", "Window Functions"),
])


# =============================================================================
# 07 — Window Functions
# =============================================================================
build_notebook("07_Window_Functions.ipynb", [
    banner("07", "Window Functions",
           "The most powerful SQL feature — rankings, running totals, and peer comparisons without GROUP BY.",
           learn=[
               "OVER clause — define a window",
               "PARTITION BY — separate windows per group",
               "ORDER BY in window — define row ordering",
               "ROW_NUMBER, RANK, DENSE_RANK, NTILE",
               "LAG and LEAD — access previous/next rows",
               "FIRST_VALUE, LAST_VALUE, NTH_VALUE",
           ],
           prereq=["CTEs and Views"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "OVER — the window clause",
        "Window functions compute a value across a set of rows related to the current row.  \n"
        "Unlike GROUP BY, they **do not collapse rows** — every input row appears in output."),
    *example('''# Running total of salary (cumulative payroll as we go down)
sql("""
SELECT
    first_name,
    dept_id,
    salary,
    SUM(salary) OVER (ORDER BY salary)       AS running_total,
    ROUND(AVG(salary) OVER (), 0)             AS company_avg
FROM employees
ORDER BY salary
""")'''),
    DIVIDER,

    section(2, "PARTITION BY — window per group",
        "`PARTITION BY` resets the window calculation for each group."),
    *example('''# Department-level running total and rank
sql("""
SELECT
    first_name,
    dept_id,
    salary,
    ROUND(AVG(salary) OVER (PARTITION BY dept_id), 0) AS dept_avg,
    salary - ROUND(AVG(salary) OVER (PARTITION BY dept_id), 0) AS vs_dept_avg,
    SUM(salary)  OVER (PARTITION BY dept_id ORDER BY salary)   AS dept_running_total
FROM employees
ORDER BY dept_id, salary
""")'''),
    DIVIDER,

    section(3, "ROW_NUMBER, RANK, DENSE_RANK",
        "| Function | Handles ties | Gap after tie |\n"
        "|----------|-------------|---------------|\n"
        "| ROW_NUMBER | Unique numbers | N/A |\n"
        "| RANK | Same rank for ties | Yes (gap) |\n"
        "| DENSE_RANK | Same rank for ties | No gap |"),
    *example('''# Compare ranking functions
sql("""
SELECT
    first_name,
    salary,
    ROW_NUMBER()  OVER (ORDER BY salary DESC) AS row_num,
    RANK()        OVER (ORDER BY salary DESC) AS rnk,
    DENSE_RANK()  OVER (ORDER BY salary DESC) AS dense_rnk
FROM employees
ORDER BY salary DESC
""")'''),
    *example('''# Top-N per group: rank within each department
sql("""
WITH ranked AS (
    SELECT
        first_name, dept_id, salary,
        DENSE_RANK() OVER (PARTITION BY dept_id ORDER BY salary DESC) AS dept_rank
    FROM employees
)
SELECT first_name, dept_id, salary, dept_rank
FROM ranked
WHERE dept_rank <= 2
ORDER BY dept_id, dept_rank
""")'''),
    DIVIDER,

    section(4, "NTILE — buckets",
        "`NTILE(n)` divides rows into n approximately equal buckets."),
    *example('''# Divide employees into 4 salary quartiles
sql("""
SELECT
    first_name,
    salary,
    NTILE(4) OVER (ORDER BY salary) AS salary_quartile
FROM employees
ORDER BY salary_quartile, salary
""")'''),
    DIVIDER,

    section(5, "LAG and LEAD — adjacent rows",
        "Access values from previous (LAG) or next (LEAD) rows without a self join."),
    *example('''# Month-over-month order count comparison
sql("""
WITH monthly AS (
    SELECT
        SUBSTR(order_date,1,7) AS month,
        COUNT(*) AS orders
    FROM orders
    GROUP BY month
)
SELECT
    month,
    orders,
    LAG(orders, 1, 0)  OVER (ORDER BY month) AS prev_month,
    orders - LAG(orders, 1, 0) OVER (ORDER BY month) AS change
FROM monthly
ORDER BY month
""")'''),
    *example('''# Employee salary vs next/previous colleague in department
sql("""
SELECT
    first_name,
    dept_id,
    salary,
    LAG(salary)  OVER (PARTITION BY dept_id ORDER BY salary) AS prev_salary,
    LEAD(salary) OVER (PARTITION BY dept_id ORDER BY salary) AS next_salary
FROM employees
ORDER BY dept_id, salary
""")'''),

    tricks([
        "Window functions run AFTER WHERE and GROUP BY — use CTEs to filter on window results.",
        "`ROW_NUMBER()` gives unique ranks — use for deduplication: `WHERE row_num = 1`.",
        "`RANK()` skips numbers after ties (1,2,2,4). `DENSE_RANK()` doesn't skip (1,2,2,3).",
        "`LAG(col, n, default)` — n=rows to look back, default for when row doesn't exist.",
        "`SUM() OVER (ORDER BY date)` — running total. Add `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW` to be explicit.",
    ]),

    facts([
        "Window functions were standardised in SQL:2003 — a major addition that changed analytical SQL.",
        "Before window functions, running totals required correlated subqueries (10-100x slower).",
        "PostgreSQL was the first major database to fully implement window functions.",
        "Google's F1 database (powering AdWords) processes window functions on petabytes daily.",
    ]),

    pitfalls([
        "Window function results can't be used in WHERE — wrap in a CTE or subquery first.",
        "`LAST_VALUE` may not give the last value in the partition without `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING`.",
        "`PARTITION BY` is optional — omitting it makes the entire table one window.",
        "`ORDER BY` in OVER is different from the query's ORDER BY — it defines the window frame order.",
    ]),

    *practice(
        warmup=[
            "Rank all employees by salary (highest first) using ROW_NUMBER.",
            "Show each employee's salary and the average salary of their department side-by-side.",
        ],
        core=[
            "For each department, find the top-2 earners using DENSE_RANK.",
            "Compute a running total of orders by date.",
            "Show month-over-month order count and percentage change.",
            "Divide products by price into 3 tiers (low, mid, high) using NTILE.",
        ],
        challenge=[
            "Find the employee with the highest salary in each department without GROUP BY.",
            "Compute a 3-month moving average of order counts.",
        ],
    ),
    solutions("""
# Top 2 per department
sql('''
    WITH ranked AS (
        SELECT first_name, dept_id, salary,
               DENSE_RANK() OVER (PARTITION BY dept_id ORDER BY salary DESC) AS rk
        FROM employees
    )
    SELECT * FROM ranked WHERE rk <= 2 ORDER BY dept_id, rk
''')

# Running order total by date
sql('''
    SELECT order_date, COUNT(*) AS daily_orders,
           SUM(COUNT(*)) OVER (ORDER BY order_date) AS cumulative
    FROM orders GROUP BY order_date ORDER BY order_date
''')

# 3-month moving average (simulate with LAG)
sql('''
    WITH monthly AS (
        SELECT SUBSTR(order_date,1,7) AS month, COUNT(*) AS cnt
        FROM orders GROUP BY month
    )
    SELECT month, cnt,
        ROUND(AVG(cnt) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 1) AS moving_avg_3m
    FROM monthly ORDER BY month
''')
"""),

    quiz([
        ("Window function vs GROUP BY — key difference?", "GROUP BY collapses rows into one per group. Window functions compute per row without collapsing — every input row appears in output with the window result as an extra column."),
        ("RANK vs DENSE_RANK?", "RANK skips numbers after ties (1,1,3). DENSE_RANK doesn't skip (1,1,2). For 'top-N per group' use DENSE_RANK to avoid skipping valid positions."),
        ("How to filter on a window function result?", "Can't use window functions in WHERE. Wrap in a CTE or subquery: `WITH w AS (SELECT ..., ROW_NUMBER() OVER ... AS rn FROM ...) SELECT ... FROM w WHERE rn = 1`."),
        ("What does LAG(col, 2, 0) mean?", "Get the value of col from 2 rows before the current row in window order. If no such row exists, return 0 (the default)."),
    ]),

    recap([
        "Window functions: compute across rows without collapsing — add OVER clause to any aggregate.",
        "PARTITION BY: reset window per group. ORDER BY in OVER: defines frame ordering.",
        "ROW_NUMBER: always unique. RANK: ties share rank, gaps follow. DENSE_RANK: ties share, no gaps.",
        "LAG/LEAD: access previous/next row values — perfect for period-over-period comparisons.",
    ]),

    next_lesson("08", "String Functions"),
])

print(f"\nSQL Part 1 (lessons 00-07) built in {ROOT.resolve()}")
