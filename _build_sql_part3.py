"""SQL notebooks Part 3 — lessons 15-20 (set operations, optimization, pivot, analytical SQL, interview patterns, mega practice)."""
from _sql_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, SETUP_CELL, ROOT,
)

# =============================================================================
# 15 — Set Operations
# =============================================================================
build_notebook("15_Set_Operations.ipynb", [
    banner("15", "Set Operations",
           "Combine result sets — UNION, UNION ALL, INTERSECT, and EXCEPT.",
           learn=[
               "UNION — combine and deduplicate",
               "UNION ALL — combine keeping duplicates",
               "INTERSECT — common rows only",
               "EXCEPT — rows in first but not second",
               "Set operations with ORDER BY and LIMIT",
               "Practical use cases for each operator",
           ],
           prereq=["Advanced Aggregations"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "UNION — combine and deduplicate",
        "`UNION` stacks two result sets and removes duplicate rows.  \n"
        "Column counts and types must match between the two SELECT statements."),
    *example('''# All locations (departments and customer cities) — deduplicated
sql("""
SELECT location AS place, 'department' AS source
FROM departments

UNION

SELECT city, 'customer'
FROM customers
ORDER BY place
""")'''),
    *example('''# UNION to combine different employee categories
sql("""
SELECT first_name, 'Manager' AS role
FROM employees
WHERE manager_id IS NULL

UNION

SELECT first_name, 'Has Manager' AS role
FROM employees
WHERE manager_id IS NOT NULL
ORDER BY role, first_name
""")'''),
    DIVIDER,

    section(2, "UNION ALL — preserve duplicates",
        "`UNION ALL` is faster — no deduplication step. Use when you want all rows."),
    *example('''# UNION ALL for reporting: combine Q1 and Q2 orders (overlapping won't happen here, but shows the pattern)
sql("""
SELECT 'Q1-2023' AS period, COUNT(*) AS orders
FROM orders WHERE order_date BETWEEN '2023-01-01' AND '2023-03-31'

UNION ALL

SELECT 'Q2-2023', COUNT(*)
FROM orders WHERE order_date BETWEEN '2023-04-01' AND '2023-06-30'
""")'''),
    *example('''# UNION ALL for grand totals (rollup pattern)
sql("""
SELECT dept_id, COUNT(*) AS headcount
FROM employees
GROUP BY dept_id

UNION ALL

SELECT NULL, COUNT(*)
FROM employees

ORDER BY dept_id
""")'''),
    DIVIDER,

    section(3, "INTERSECT — rows in both",
        "`INTERSECT` returns only rows that appear in BOTH result sets."),
    *example('''# Customers who are also in New York AND placed orders
sql("""
SELECT customer_id FROM customers WHERE country = 'USA'

INTERSECT

SELECT customer_id FROM orders WHERE status = 'completed'

""")
print()

# Show the actual customer names
sql("""
SELECT c.name, c.country
FROM customers c
WHERE c.customer_id IN (
    SELECT customer_id FROM customers WHERE country = 'USA'
    INTERSECT
    SELECT customer_id FROM orders WHERE status = 'completed'
)
""")'''),
    DIVIDER,

    section(4, "EXCEPT — rows in first but not second",
        "`EXCEPT` returns rows in the first result set that don't appear in the second."),
    *example('''# Products that have NEVER been ordered
sql("""
SELECT product_id FROM products

EXCEPT

SELECT DISTINCT product_id FROM orders
""")
print()

# With product details
sql("""
SELECT p.product_name, p.category, p.price
FROM products p
WHERE p.product_id IN (
    SELECT product_id FROM products
    EXCEPT
    SELECT DISTINCT product_id FROM orders
)
""")'''),
    *example('''# Customers who signed up but never ordered
sql("""
SELECT c.name, c.join_date
FROM customers c
WHERE c.customer_id IN (
    SELECT customer_id FROM customers
    EXCEPT
    SELECT DISTINCT customer_id FROM orders
)
""")'''),

    tricks([
        "`UNION ALL` is always faster than `UNION` — only use `UNION` when you actually need deduplication.",
        "Column names in the result come from the FIRST SELECT — subsequent SELECTs just provide data.",
        "Set operations require matching number of columns and compatible types.",
        "`EXCEPT` = set difference. `INTERSECT` = set intersection. `UNION` = set union.",
        "ORDER BY after a set operation applies to the final result — use column position: `ORDER BY 1`.",
    ]),

    facts([
        "UNION, INTERSECT, EXCEPT are set theory operations — they correspond to ∪, ∩, \\ in mathematics.",
        "INTERSECT and EXCEPT have higher precedence than UNION in SQL standard.",
        "MySQL didn't add INTERSECT and EXCEPT until version 8.0.31 (2022) — they're surprisingly rare.",
        "UNION ALL is commonly used in data warehouse ETL to combine data from multiple source tables.",
    ]),

    pitfalls([
        "Column count mismatch between UNION parts causes an error — pad with NULLs if needed.",
        "UNION deduplicates based on all columns — two rows are 'same' only if every column matches.",
        "EXCEPT is NOT commutative: `A EXCEPT B` ≠ `B EXCEPT A`.",
        "Performance: INTERSECT/EXCEPT internally sort and deduplicate — can be slow on large tables.",
    ]),

    *practice(
        warmup=[
            "List all unique cities from both departments (location) and customers (city).",
            "Find product IDs that appear in orders.",
        ],
        core=[
            "Find customers who placed both a 'completed' AND a 'shipped' order (INTERSECT on customer_id).",
            "Find employees in Engineering (dept 1) who are NOT managers (EXCEPT).",
            "Combine all product categories with all department locations using UNION ALL.",
            "Use UNION ALL to create a report: rows of (month, orders) for each month plus a 'Total' row.",
        ],
        challenge=[
            "Find customers who ordered in January 2023 but NOT in any later month.",
            "Create a single result showing: products ordered, products never ordered, with a label column.",
        ],
    ),
    solutions("""
# All unique cities (dept locations + customer cities)
sql('''
    SELECT location AS city FROM departments
    UNION
    SELECT city FROM customers
    ORDER BY city
''')

# Customers with both completed and shipped orders
sql('''
    SELECT customer_id FROM orders WHERE status = 'completed'
    INTERSECT
    SELECT customer_id FROM orders WHERE status = 'shipped'
''')

# Products ordered in Jan 2023 but not later
sql('''
    SELECT DISTINCT product_id FROM orders
    WHERE strftime('%Y-%m', order_date) = '2023-01'
    EXCEPT
    SELECT DISTINCT product_id FROM orders
    WHERE order_date > '2023-01-31'
''')

# Products ordered vs never ordered
sql('''
    SELECT product_id, product_name, 'ordered' AS status FROM products
    WHERE product_id IN (SELECT DISTINCT product_id FROM orders)
    UNION ALL
    SELECT product_id, product_name, 'never ordered' FROM products
    WHERE product_id NOT IN (SELECT DISTINCT product_id FROM orders)
    ORDER BY status, product_id
''')
"""),

    quiz([
        ("UNION vs UNION ALL — when to use which?", "UNION removes duplicate rows (slower, involves sort). UNION ALL keeps all rows (faster, no dedup). Use UNION ALL by default; use UNION only when dedup is required."),
        ("What must match between UNION parts?", "Number of columns must match. Column data types should be compatible (SQLite is flexible). Column names come from the first SELECT."),
        ("What does EXCEPT return?", "Rows that exist in the FIRST SELECT but NOT in the SECOND. Like set subtraction: A minus B. Order matters — A EXCEPT B ≠ B EXCEPT A."),
        ("Alternative to INTERSECT?", "EXISTS or IN: `SELECT ... WHERE EXISTS (SELECT 1 FROM other WHERE key = outer.key)`. Or JOIN: `SELECT a.* FROM a JOIN b ON a.key = b.key`. INTERSECT is cleaner when columns align."),
    ]),

    recap([
        "UNION: combine + deduplicate. UNION ALL: combine all rows (faster).",
        "INTERSECT: rows in both result sets. EXCEPT: rows in first but not second.",
        "Set operations require matching column count. Result column names from first SELECT.",
        "ORDER BY after a set operation applies to the final result.",
    ]),

    next_lesson("16", "Query Optimization"),
])


# =============================================================================
# 16 — Query Optimization
# =============================================================================
build_notebook("16_Query_Optimization.ipynb", [
    banner("16", "Query Optimization",
           "Write fast queries — execution plans, index strategies, and common rewrites.",
           learn=[
               "Reading EXPLAIN QUERY PLAN output",
               "Full scan vs index scan vs index seek",
               "Rewriting slow queries for better plans",
               "Avoiding anti-patterns: functions on indexed columns, SELECT *",
               "Index coverage and selectivity",
               "Query profiling best practices",
           ],
           prereq=["Set Operations"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "EXPLAIN QUERY PLAN",
        "Shows how SQLite plans to execute a query. Key phrases:  \n\n"
        "- `SCAN TABLE t` — full table scan (reads every row) — slow  \n"
        "- `SEARCH TABLE t USING INDEX i` — index lookup — fast  \n"
        "- `SEARCH TABLE t USING INTEGER PRIMARY KEY` — rowid lookup — fastest"),
    *example('''# Create useful indexes first
conn.executescript("""
CREATE INDEX IF NOT EXISTS idx_emp_dept   ON employees(dept_id);
CREATE INDEX IF NOT EXISTS idx_emp_salary ON employees(salary);
CREATE INDEX IF NOT EXISTS idx_ord_cust   ON orders(customer_id);
CREATE INDEX IF NOT EXISTS idx_ord_prod   ON orders(product_id);
CREATE INDEX IF NOT EXISTS idx_ord_date   ON orders(order_date);
CREATE INDEX IF NOT EXISTS idx_prod_cat   ON products(category);
""")
print("Indexes ready")
print()

# Full scan vs index scan
print("=== Full scan ===")
sql("EXPLAIN QUERY PLAN SELECT * FROM employees WHERE dept_id = 1")
print()
print("=== Index scan (after creating idx_emp_dept) ===")
sql("EXPLAIN QUERY PLAN SELECT * FROM employees WHERE dept_id = 1")'''),
    DIVIDER,

    section(2, "Anti-pattern: functions on indexed columns",
        "Wrapping an indexed column in a function defeats the index."),
    *example('''# BAD: function on indexed column — forces full scan
print("=== BAD: function on hire_date ===")
sql("EXPLAIN QUERY PLAN SELECT * FROM employees WHERE strftime('%Y', hire_date) = '2020'")
print()

# GOOD: rewrite to preserve index usage
print("=== GOOD: range filter — can use index ===")
sql("EXPLAIN QUERY PLAN SELECT * FROM employees WHERE hire_date BETWEEN '2020-01-01' AND '2020-12-31'")
print()

# Rewrite UPPER(col) pattern
print("=== BAD: UPPER on column ===")
sql("EXPLAIN QUERY PLAN SELECT * FROM employees WHERE UPPER(first_name) = 'ALICE'")
print()

# Solution: store data consistently (lowercase/uppercase) or use LIKE
print("=== BETTER: LIKE for case-insensitive ===")
sql("EXPLAIN QUERY PLAN SELECT * FROM employees WHERE first_name LIKE 'Alice'")'''),
    DIVIDER,

    section(3, "Rewriting slow queries",
        "Common rewrites that improve performance."),
    *example('''# Pattern 1: IN subquery vs EXISTS (both good; EXISTS short-circuits)
print("=== IN subquery ===")
sql("EXPLAIN QUERY PLAN SELECT * FROM customers WHERE customer_id IN (SELECT customer_id FROM orders WHERE status='completed')")
print()
print("=== EXISTS (often faster, short-circuits) ===")
sql("""EXPLAIN QUERY PLAN
SELECT * FROM customers c
WHERE EXISTS (SELECT 1 FROM orders o WHERE o.customer_id=c.customer_id AND o.status='completed')""")'''),
    *example('''# Pattern 2: COUNT(*) vs COUNT(col) — COUNT(*) is optimised
sql("EXPLAIN QUERY PLAN SELECT COUNT(*) FROM employees")
print()
sql("EXPLAIN QUERY PLAN SELECT COUNT(manager_id) FROM employees")
print()

# Pattern 3: Avoid SELECT * in production
print("SELECT * scans full rows — name only needed columns:")
sql("EXPLAIN QUERY PLAN SELECT emp_id, first_name FROM employees WHERE dept_id = 1")'''),
    DIVIDER,

    section(4, "Query rewrite catalog",
        "A quick reference of slow patterns and their fast equivalents."),
    *example('''# Slow: DISTINCT when GROUP BY suffices
# Fast: GROUP BY (can use indexes)

# Slow: subquery in SELECT for every row
# Fast: JOIN for bulk retrieval

# Show: scalar subquery vs JOIN approach
print("=== Correlated subquery (slow for large tables) ===")
sql("""EXPLAIN QUERY PLAN
SELECT e.first_name,
       (SELECT d.dept_name FROM departments d WHERE d.dept_id = e.dept_id)
FROM employees e""")

print()
print("=== JOIN (fast, single pass) ===")
sql("""EXPLAIN QUERY PLAN
SELECT e.first_name, d.dept_name
FROM employees e JOIN departments d ON e.dept_id = d.dept_id""")'''),
    *example('''# Pattern 4: ORDER BY on non-indexed column — full sort
print("ORDER BY non-indexed:")
sql("EXPLAIN QUERY PLAN SELECT * FROM employees ORDER BY last_name")
print()

# Create the index to fix it
conn.execute("CREATE INDEX IF NOT EXISTS idx_emp_last ON employees(last_name)")
conn.commit()
print("ORDER BY with index:")
sql("EXPLAIN QUERY PLAN SELECT * FROM employees ORDER BY last_name")'''),

    tricks([
        "Run `EXPLAIN QUERY PLAN` before every new query on large tables in production.",
        "Prefer range predicates (`col BETWEEN a AND b`) over function predicates (`YEAR(col) = 2023`).",
        "Avoid `SELECT *` in production code — name columns explicitly to use covering indexes.",
        "`NOT IN` → `NOT EXISTS` for null-safety AND better plan in some databases.",
        "Filter early with WHERE before GROUP BY — reduces rows for aggregation.",
    ]),

    facts([
        "A 10x query improvement is often achievable by just adding the right index.",
        "PostgreSQL's `EXPLAIN ANALYZE` shows actual execution time in milliseconds.",
        "Query optimizers have improved dramatically — modern ones often find the right plan automatically.",
        "The most expensive SQL operation is usually a hash join on unindexed large tables — O(n+m).",
    ]),

    pitfalls([
        "Premature optimization: don't index everything before you know the query patterns.",
        "LIKE '%pattern%' always scans — no index helps. Consider full-text search for this pattern.",
        "OR conditions can prevent index merging — UNION may be faster than OR on different columns.",
        "Implicit type conversion: `WHERE emp_id = '1'` (string vs integer) — can defeat indexes.",
    ]),

    *practice(
        warmup=[
            "Run EXPLAIN QUERY PLAN on SELECT * FROM orders WHERE status = 'pending'.",
            "Create an index on orders(status) and re-check the plan.",
        ],
        core=[
            "Rewrite: `WHERE strftime('%Y', hire_date) = '2019'` to use a range filter.",
            "Compare EXPLAIN plans: correlated subquery vs JOIN for employee + department name.",
            "Identify which index a query on `employees WHERE dept_id = 1 AND salary > 70000` would use.",
            "Rewrite a slow NOT IN to use NOT EXISTS.",
        ],
        challenge=[
            "Write a query that finds the top customer by revenue — optimize it with appropriate indexes and verify with EXPLAIN.",
            "Analyze 5 different queries in this notebook and categorize each as 'index scan' or 'full scan' based on EXPLAIN output.",
        ],
    ),
    solutions("""
# Range rewrite for year filter
sql('''EXPLAIN QUERY PLAN
SELECT * FROM employees
WHERE hire_date BETWEEN '2019-01-01' AND '2019-12-31'
''')

# NOT EXISTS rewrite
sql('''EXPLAIN QUERY PLAN
SELECT p.product_name FROM products p
WHERE NOT EXISTS (
    SELECT 1 FROM orders o WHERE o.product_id = p.product_id
)
''')

# Top customer by revenue
conn.execute("CREATE INDEX IF NOT EXISTS idx_ord_cust2 ON orders(customer_id)")
conn.commit()
sql('''
    SELECT c.name, ROUND(SUM(o.quantity * p.price),2) AS revenue
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    JOIN products p  ON o.product_id  = p.product_id
    GROUP BY o.customer_id, c.name
    ORDER BY revenue DESC LIMIT 1
''')
"""),

    quiz([
        ("SCAN TABLE vs SEARCH TABLE in EXPLAIN — which is faster?", "SEARCH TABLE (using an index) is faster — O(log n). SCAN TABLE is a full sequential scan — O(n). For large tables, this is the difference between milliseconds and seconds."),
        ("Why do functions on indexed columns defeat indexes?", "The index stores raw column values. If you apply a function like UPPER(col) or YEAR(col), the database must compute the function for EVERY row to compare — the index's sorted order is useless."),
        ("DISTINCT vs GROUP BY performance?", "GROUP BY is often faster because it can use indexes. DISTINCT is semantically similar but may use a different plan. For simple dedup, both perform similarly in SQLite."),
        ("When is a full scan actually better than an index?", "When reading most of the table (low selectivity: e.g., status='active' for 90% of rows), or when the table is tiny (< few hundred rows). The index lookup overhead exceeds sequential scan cost."),
    ]),

    recap([
        "EXPLAIN QUERY PLAN: 'SCAN TABLE' = slow full scan; 'SEARCH TABLE USING INDEX' = fast.",
        "Anti-patterns: functions on indexed cols, SELECT *, correlated subqueries for bulk data.",
        "Rewrites: range predicates instead of functions, JOINs instead of correlated subqueries.",
        "Right index on the right column — run EXPLAIN before optimizing, measure after.",
    ]),

    next_lesson("17", "Pivot and Reporting"),
])


# =============================================================================
# 17 — Pivot and Reporting
# =============================================================================
build_notebook("17_Pivot_Reporting.ipynb", [
    banner("17", "Pivot and Reporting",
           "Turn rows into columns — CASE WHEN pivots and cross-tab reporting.",
           learn=[
               "Manual pivot with CASE WHEN",
               "Multi-dimension cross-tab reports",
               "Cumulative and running reports",
               "Top-N report per category",
               "Report formatting: labels, totals, percentages",
               "Combining pivot with window functions",
           ],
           prereq=["Query Optimization"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Basic pivot — rows to columns",
        "Transform categorical row values into separate columns using CASE WHEN."),
    *example('''# Monthly order counts — each month becomes a column
sql("""
SELECT
    strftime('%Y', order_date) AS year,
    SUM(CASE WHEN strftime('%m',order_date)='01' THEN 1 ELSE 0 END) AS jan,
    SUM(CASE WHEN strftime('%m',order_date)='02' THEN 1 ELSE 0 END) AS feb,
    SUM(CASE WHEN strftime('%m',order_date)='03' THEN 1 ELSE 0 END) AS mar,
    SUM(CASE WHEN strftime('%m',order_date)='04' THEN 1 ELSE 0 END) AS apr,
    SUM(CASE WHEN strftime('%m',order_date)='05' THEN 1 ELSE 0 END) AS may,
    SUM(CASE WHEN strftime('%m',order_date)='06' THEN 1 ELSE 0 END) AS jun,
    COUNT(*) AS total
FROM orders
GROUP BY year
""")'''),
    DIVIDER,

    section(2, "Two-dimension cross-tab",
        "Rows = one category, columns = another category, values = aggregated metric."),
    *example('''# Cross-tab: department (rows) x salary band (columns)
sql("""
SELECT
    d.dept_name                                                               AS department,
    SUM(CASE WHEN e.salary < 60000               THEN 1 ELSE 0 END)          AS junior,
    SUM(CASE WHEN e.salary BETWEEN 60000 AND 79999 THEN 1 ELSE 0 END)        AS mid,
    SUM(CASE WHEN e.salary >= 80000               THEN 1 ELSE 0 END)         AS senior,
    COUNT(*)                                                                  AS total,
    ROUND(AVG(e.salary), 0)                                                   AS avg_salary
FROM employees e
JOIN departments d ON e.dept_id = d.dept_id
GROUP BY d.dept_name
ORDER BY avg_salary DESC
""")'''),
    *example('''# Cross-tab: category (rows) x status (cols) — order revenue
sql("""
SELECT
    p.category,
    ROUND(SUM(CASE WHEN o.status='completed' THEN o.quantity*p.price ELSE 0 END), 2) AS completed,
    ROUND(SUM(CASE WHEN o.status='shipped'   THEN o.quantity*p.price ELSE 0 END), 2) AS shipped,
    ROUND(SUM(CASE WHEN o.status='pending'   THEN o.quantity*p.price ELSE 0 END), 2) AS pending,
    ROUND(SUM(o.quantity * p.price), 2)                                               AS total_rev
FROM orders o
JOIN products p ON o.product_id = p.product_id
GROUP BY p.category
ORDER BY total_rev DESC
""")'''),
    DIVIDER,

    section(3, "Top-N per category report",
        "Show the top N items per group — combine window functions with filters."),
    *example('''# Top 2 products by revenue per category
sql("""
WITH product_rev AS (
    SELECT
        p.product_name,
        p.category,
        ROUND(SUM(o.quantity * p.price), 2)  AS revenue,
        ROW_NUMBER() OVER (PARTITION BY p.category ORDER BY SUM(o.quantity * p.price) DESC) AS rk
    FROM products p
    JOIN orders o ON p.product_id = o.product_id
    GROUP BY p.product_id, p.product_name, p.category
)
SELECT category, product_name, revenue, rk
FROM product_rev
WHERE rk <= 2
ORDER BY category, rk
""")'''),
    DIVIDER,

    section(4, "Report with totals and percentages",
        "Production-quality reports include subtotals, grand totals, and percentage share."),
    *example('''# Sales report: category, revenue, % of total
sql("""
WITH cat_rev AS (
    SELECT p.category,
           ROUND(SUM(o.quantity * p.price), 2) AS revenue
    FROM orders o
    JOIN products p ON o.product_id = p.product_id
    GROUP BY p.category
),
total AS (SELECT SUM(revenue) AS grand_total FROM cat_rev)
SELECT
    cr.category,
    cr.revenue,
    ROUND(100.0 * cr.revenue / t.grand_total, 1) AS pct_of_total
FROM cat_rev cr, total t
ORDER BY cr.revenue DESC
""")'''),
    *example('''# Running percentage (cumulative share) by product
sql("""
WITH prod_rev AS (
    SELECT p.product_name,
           ROUND(SUM(o.quantity * p.price), 2) AS revenue
    FROM orders o JOIN products p ON o.product_id = p.product_id
    GROUP BY p.product_id, p.product_name
),
total AS (SELECT SUM(revenue) AS grand_total FROM prod_rev)
SELECT
    pr.product_name,
    pr.revenue,
    ROUND(100.0 * pr.revenue / t.grand_total, 1) AS pct,
    ROUND(100.0 * SUM(pr.revenue) OVER (ORDER BY pr.revenue DESC) / t.grand_total, 1) AS cumulative_pct
FROM prod_rev pr, total t
ORDER BY pr.revenue DESC
""")'''),

    tricks([
        "Always add a `total` column to pivot tables — easy validation that no data is lost.",
        "Add `ELSE 0` (not ELSE NULL) in pivot CASE WHEN — SUM of NULLs is NULL, SUM of zeros works.",
        "Combine ROW_NUMBER() with a WHERE rk <= N filter for top-N per group reports.",
        "Cross-tab cells as percentages: `ROUND(100.0 * SUM(CASE ...) / COUNT(*), 1)` per cell.",
        "Python pandas `pivot_table()` is better for dynamic columns — use SQL for fixed pivot layouts.",
    ]),

    facts([
        "PIVOT keyword exists in SQL Server and Oracle — `SELECT ... FROM t PIVOT (SUM(val) FOR col IN (...)) AS p`.",
        "PostgreSQL uses `crosstab()` from the tablefunc extension for dynamic pivots.",
        "Excel's pivot tables inspired SQL pivoting — the concepts are identical, only syntax differs.",
        "A 'star schema' in data warehousing pre-pivots data for reporting speed.",
    ]),

    pitfalls([
        "Hard-coded pivot columns break when new categories are added — document and automate column updates.",
        "Pivot with NULL data: products with no orders show NULLs — wrap cells in COALESCE(..., 0).",
        "Large cross-tabs become unreadable quickly — limit to 5-7 columns for human consumption.",
        "Don't confuse pivot (rows → columns) with unpivot (columns → rows) — they're inverses.",
    ]),

    *practice(
        warmup=[
            "Show total orders and revenue per status in a single pivot row.",
            "Count employees per department in columns (eng, sales, mktg, hr, finance).",
        ],
        core=[
            "Build a monthly revenue pivot (months as columns) for 2023.",
            "Show top 3 customers by total spend, with each order status as a separate column.",
            "Create a report: for each country, show customer count and total order value.",
            "Add a grand total row to the department salary band cross-tab.",
        ],
        challenge=[
            "Create a 'customer retention' report: customers who ordered in each quarter of 2023.",
            "Build a product popularity heatmap: rows=category, cols=month, values=orders.",
        ],
    ),
    solutions("""
# Monthly revenue pivot
sql('''
    SELECT
        strftime('%Y', o.order_date) AS year,
        ROUND(SUM(CASE WHEN strftime('%m',o.order_date)='01' THEN o.quantity*p.price ELSE 0 END),2) AS jan,
        ROUND(SUM(CASE WHEN strftime('%m',o.order_date)='02' THEN o.quantity*p.price ELSE 0 END),2) AS feb,
        ROUND(SUM(CASE WHEN strftime('%m',o.order_date)='03' THEN o.quantity*p.price ELSE 0 END),2) AS mar,
        ROUND(SUM(CASE WHEN strftime('%m',o.order_date)='04' THEN o.quantity*p.price ELSE 0 END),2) AS apr,
        ROUND(SUM(CASE WHEN strftime('%m',o.order_date)='05' THEN o.quantity*p.price ELSE 0 END),2) AS may,
        ROUND(SUM(CASE WHEN strftime('%m',o.order_date)='06' THEN o.quantity*p.price ELSE 0 END),2) AS jun
    FROM orders o JOIN products p ON o.product_id = p.product_id
    GROUP BY year
''')

# Country report
sql('''
    SELECT c.country,
           COUNT(DISTINCT c.customer_id) AS customers,
           COUNT(o.order_id) AS orders,
           ROUND(SUM(o.quantity * p.price),2) AS total_value
    FROM customers c
    LEFT JOIN orders o ON c.customer_id = o.customer_id
    LEFT JOIN products p ON o.product_id = p.product_id
    GROUP BY c.country ORDER BY total_value DESC
''')
"""),

    quiz([
        ("How does a SQL pivot work?", "Use CASE WHEN to conditionally include values, then wrap in SUM/COUNT. Each unique category value becomes one CASE WHEN clause, producing one output column."),
        ("Pivot vs UNPIVOT?", "Pivot: rows→columns (e.g., status values become column names). Unpivot: columns→rows (normalise wide data). Pivot uses CASE WHEN in SQL; Unpivot uses UNION ALL."),
        ("Why add ELSE 0 in pivot CASE WHEN?", "Without ELSE, non-matching rows produce NULL. SUM(NULL, NULL, ...) = NULL. With ELSE 0, non-matching rows contribute 0 to the SUM, giving correct totals."),
        ("What is a cross-tab?", "A two-dimensional pivot table where rows = one dimension, columns = another, and cells = an aggregated value (count, sum, avg). A generalization of the pivot pattern."),
    ]),

    recap([
        "Pivot: `SUM(CASE WHEN col='value' THEN metric ELSE 0 END)` — one CASE per output column.",
        "Cross-tab: rows = one category, columns = another, cells = aggregate.",
        "Top-N per group: ROW_NUMBER() OVER (PARTITION BY grp ORDER BY metric) with WHERE rk <= N.",
        "Always add totals and percentage columns for production-ready reports.",
    ]),

    next_lesson("18", "Analytical SQL"),
])


# =============================================================================
# 18 — Analytical SQL
# =============================================================================
build_notebook("18_Analytical_SQL.ipynb", [
    banner("18", "Analytical SQL",
           "Advanced analytics — running totals, moving averages, gaps and islands, time series.",
           learn=[
               "Running SUM and running COUNT",
               "Moving averages with window frames",
               "LAG/LEAD for period comparisons",
               "FIRST_VALUE and LAST_VALUE",
               "Gaps and islands problem",
               "Consecutive and cumulative patterns",
           ],
           prereq=["Pivot and Reporting"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Running totals",
        "`SUM(col) OVER (ORDER BY date)` computes a cumulative running total."),
    *example('''# Daily orders and cumulative order count
sql("""
WITH daily AS (
    SELECT order_date, COUNT(*) AS daily_count
    FROM orders
    GROUP BY order_date
)
SELECT
    order_date,
    daily_count,
    SUM(daily_count) OVER (ORDER BY order_date
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running_total
FROM daily
ORDER BY order_date
""")'''),
    *example('''# Running revenue total
sql("""
WITH daily_rev AS (
    SELECT o.order_date,
           ROUND(SUM(o.quantity * p.price), 2) AS daily_revenue
    FROM orders o JOIN products p ON o.product_id = p.product_id
    GROUP BY o.order_date
)
SELECT
    order_date,
    daily_revenue,
    ROUND(SUM(daily_revenue) OVER (ORDER BY order_date), 2) AS cumulative_revenue
FROM daily_rev
ORDER BY order_date
""")'''),
    DIVIDER,

    section(2, "Moving averages with window frames",
        "Window frames control which rows are included: `ROWS BETWEEN N PRECEDING AND CURRENT ROW`."),
    *example('''# 3-day moving average of order counts
sql("""
WITH daily AS (
    SELECT order_date, COUNT(*) AS cnt
    FROM orders GROUP BY order_date
)
SELECT
    order_date,
    cnt,
    ROUND(AVG(cnt) OVER (
        ORDER BY order_date
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ), 2) AS moving_avg_3d,
    ROUND(AVG(cnt) OVER (
        ORDER BY order_date
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    ), 2) AS moving_avg_7d
FROM daily
ORDER BY order_date
""")'''),
    DIVIDER,

    section(3, "LAG and LEAD for period comparison",
        "Access previous and next rows for period-over-period analysis."),
    *example('''# Month-over-month order count comparison
sql("""
WITH monthly AS (
    SELECT strftime('%Y-%m', order_date) AS month,
           COUNT(*) AS orders,
           ROUND(SUM(o.quantity * p.price), 2) AS revenue
    FROM orders o JOIN products p ON o.product_id = p.product_id
    GROUP BY month
)
SELECT
    month,
    orders,
    LAG(orders) OVER (ORDER BY month) AS prev_orders,
    orders - LAG(orders) OVER (ORDER BY month) AS delta,
    revenue,
    LAG(revenue) OVER (ORDER BY month) AS prev_revenue,
    ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month))
          / LAG(revenue) OVER (ORDER BY month), 1) AS pct_change
FROM monthly
ORDER BY month
""")'''),
    DIVIDER,

    section(4, "FIRST_VALUE and LAST_VALUE",
        "Retrieve the first or last value in a partition."),
    *example('''# Each employee's first hire in their department vs their own hire date
sql("""
SELECT
    first_name,
    dept_id,
    hire_date,
    FIRST_VALUE(hire_date) OVER (
        PARTITION BY dept_id ORDER BY hire_date
        ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
    ) AS first_hire_in_dept,
    LAST_VALUE(hire_date) OVER (
        PARTITION BY dept_id ORDER BY hire_date
        ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
    ) AS last_hire_in_dept
FROM employees
ORDER BY dept_id, hire_date
""")'''),
    DIVIDER,

    section(5, "Gaps and islands",
        "Find consecutive sequences (islands) and gaps between them."),
    *example('''# Consecutive order IDs — find the 'islands' of consecutive IDs
sql("""
WITH numbered AS (
    SELECT
        order_id,
        order_id - ROW_NUMBER() OVER (ORDER BY order_id) AS grp
    FROM orders
)
SELECT
    grp,
    MIN(order_id) AS island_start,
    MAX(order_id) AS island_end,
    COUNT(*) AS island_size
FROM numbered
GROUP BY grp
ORDER BY island_start
""")'''),
    *example('''# Active customers per month (who placed orders)
sql("""
WITH cust_months AS (
    SELECT DISTINCT customer_id, strftime('%Y-%m', order_date) AS month
    FROM orders
)
SELECT month, COUNT(DISTINCT customer_id) AS active_customers
FROM cust_months
GROUP BY month
ORDER BY month
""")'''),

    tricks([
        "`ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW` — explicit running total frame.",
        "`ROWS BETWEEN 2 PRECEDING AND CURRENT ROW` — 3-row moving window (current + 2 before).",
        "For LAST_VALUE to work correctly, you MUST specify `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING`.",
        "Gaps-and-islands: `id - ROW_NUMBER()` creates a constant group identifier for consecutive sequences.",
        "Period comparison: `LAG(col, 12)` compares to same month last year (in monthly data).",
    ]),

    facts([
        "Moving averages are used in stock analysis, weather forecasting, and operational metrics.",
        "Gaps and islands is a classic SQL puzzle — appears in almost every senior SQL interview.",
        "Window frame syntax `ROWS BETWEEN` was added in SQL:2003. `RANGE BETWEEN` is less common.",
        "Snowflake and BigQuery support `QUALIFY` clause to filter window function results directly (no subquery needed).",
    ]),

    pitfalls([
        "LAST_VALUE without explicit frame uses default frame (`ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`) — gives wrong results.",
        "LAG(col) returns NULL for the first row — use `LAG(col, 1, 0)` to provide a default.",
        "Moving average on sparse dates: gaps in dates create 'windows' with fewer than N rows — the average is still correct but based on fewer points.",
        "Running total resets per partition: `SUM() OVER (PARTITION BY grp ORDER BY date)` — separate running total per group.",
    ]),

    *practice(
        warmup=[
            "Compute a cumulative order count ordered by order_date.",
            "Find each employee's salary vs the department's earliest hire's salary.",
        ],
        core=[
            "Compute a 3-month moving average of order revenue.",
            "Show month-over-month percentage change in order count.",
            "For each customer, show their orders and a running total of their spend.",
            "Find the department that grew headcount the most (using hire dates).",
        ],
        challenge=[
            "Identify 'gap' periods where no orders were placed (days with zero orders between the first and last order).",
            "Compute a 'retention rate': percentage of customers from each month who also ordered the following month.",
        ],
    ),
    solutions("""
# Running customer spend
sql('''
    WITH ord_val AS (
        SELECT o.customer_id, o.order_date,
               ROUND(o.quantity * p.price, 2) AS val
        FROM orders o JOIN products p ON o.product_id = p.product_id
    )
    SELECT c.name, ov.order_date, ov.val,
           ROUND(SUM(ov.val) OVER (PARTITION BY ov.customer_id ORDER BY ov.order_date), 2) AS running_spend
    FROM ord_val ov JOIN customers c ON ov.customer_id = c.customer_id
    ORDER BY c.name, ov.order_date
''')

# 3-month moving revenue
sql('''
    WITH monthly AS (
        SELECT strftime('%Y-%m', o.order_date) AS month,
               ROUND(SUM(o.quantity * p.price), 2) AS revenue
        FROM orders o JOIN products p ON o.product_id = p.product_id
        GROUP BY month
    )
    SELECT month, revenue,
           ROUND(AVG(revenue) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS ma3
    FROM monthly ORDER BY month
''')
"""),

    quiz([
        ("What is a window frame?", "The subset of rows within a partition that a window function considers for each row. Defined with ROWS BETWEEN ... PRECEDING AND ... FOLLOWING. Default is RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW."),
        ("ROWS BETWEEN vs RANGE BETWEEN?", "ROWS: counts physical rows (strict). RANGE: includes all rows with the same ORDER BY value (handles ties differently). ROWS is more predictable and usually preferred."),
        ("Why does LAST_VALUE often give wrong results?", "The default frame ends at CURRENT ROW, so LAST_VALUE returns the current row's value, not the partition's last. Fix: ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING."),
        ("Gaps and islands — what is the key insight?", "`id - ROW_NUMBER()` is constant for consecutive integers. If IDs are consecutive, the difference is the same for all rows in that island. Gaps change the constant, creating new groups."),
    ]),

    recap([
        "Running total: `SUM(col) OVER (ORDER BY date ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)`.",
        "Moving average: `AVG(col) OVER (ORDER BY date ROWS BETWEEN N PRECEDING AND CURRENT ROW)`.",
        "LAG/LEAD: access previous/next rows — perfect for period-over-period comparisons.",
        "Gaps and islands: `id - ROW_NUMBER()` creates constant group IDs for consecutive sequences.",
    ]),

    next_lesson("19", "SQL Interview Patterns"),
])


# =============================================================================
# 19 — SQL Interview Patterns
# =============================================================================
build_notebook("19_Interview_Patterns.ipynb", [
    banner("19", "SQL Interview Patterns",
           "Ace SQL interviews — classic patterns, LeetCode-style problems, and real-world scenarios.",
           learn=[
               "Top-N per group (the most common interview question)",
               "Nth highest value without window functions",
               "Finding duplicate rows",
               "Consecutive number sequences",
               "Self-referential queries (org charts)",
               "LeetCode-style problem catalog",
           ],
           prereq=["Analytical SQL"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Pattern 1 — Top-N per group",
        "Find the top N rows per category — appears in ~60% of SQL interviews.  \n"
        "**Best approach**: ROW_NUMBER() OVER (PARTITION BY group ORDER BY metric DESC)"),
    *example('''# Top-2 earners per department (interview classic)
sql("""
WITH ranked AS (
    SELECT
        e.first_name,
        d.dept_name,
        e.salary,
        DENSE_RANK() OVER (
            PARTITION BY e.dept_id
            ORDER BY e.salary DESC
        ) AS salary_rank
    FROM employees e
    JOIN departments d ON e.dept_id = d.dept_id
)
SELECT dept_name, first_name, salary, salary_rank
FROM ranked
WHERE salary_rank <= 2
ORDER BY dept_name, salary_rank
""")'''),
    DIVIDER,

    section(2, "Pattern 2 — Nth highest value",
        "Second highest salary without window functions."),
    *example('''# Second highest salary — multiple approaches
print("=== Method 1: subquery ===")
sql("""
SELECT MAX(salary) AS second_highest
FROM employees
WHERE salary < (SELECT MAX(salary) FROM employees)
""")
print()

print("=== Method 2: DENSE_RANK window ===")
sql("""
SELECT salary AS second_highest
FROM (
    SELECT salary, DENSE_RANK() OVER (ORDER BY salary DESC) AS rk
    FROM employees
) WHERE rk = 2
LIMIT 1
""")
print()

print("=== Method 3: OFFSET ===")
sql("""
SELECT DISTINCT salary AS second_highest
FROM employees
ORDER BY salary DESC
LIMIT 1 OFFSET 1
""")'''),
    DIVIDER,

    section(3, "Pattern 3 — Finding duplicates",
        "Detect duplicate rows — by key column or full row."),
    *example('''# Insert a duplicate to demo
conn.execute("INSERT INTO customers VALUES (11,'John Smith','john2@example.com','Boston','USA','2023-01-01')")
conn.commit()

# Find duplicate names
sql("""
SELECT name, COUNT(*) AS occurrences
FROM customers
GROUP BY name
HAVING occurrences > 1
""")
print()

# Find and show all duplicate rows
sql("""
SELECT *
FROM customers
WHERE name IN (
    SELECT name FROM customers GROUP BY name HAVING COUNT(*) > 1
)
ORDER BY name
""")'''),
    *example('''# Delete duplicates — keep the one with smallest customer_id
conn.execute("""
DELETE FROM customers
WHERE customer_id NOT IN (
    SELECT MIN(customer_id)
    FROM customers
    GROUP BY name
)
""")
conn.commit()
print("After dedup:")
sql("SELECT customer_id, name FROM customers ORDER BY customer_id")'''),
    DIVIDER,

    section(4, "Pattern 4 — Consecutive sequences",
        "Find rows with consecutive values — classic gaps and islands."),
    *example('''# Employees hired on consecutive months
sql("""
WITH hire_months AS (
    SELECT
        first_name,
        hire_date,
        strftime('%Y-%m', hire_date) AS hire_month,
        strftime('%Y-%m', hire_date, '-1 month') AS prev_month
    FROM employees
),
hired_in_month AS (
    SELECT DISTINCT hire_month FROM hire_months
)
SELECT h.hire_month,
       CASE WHEN p.hire_month IS NOT NULL THEN 'consecutive' ELSE 'gap before' END AS sequence
FROM hired_in_month h
LEFT JOIN hired_in_month p ON h.hire_month = (
    SELECT MIN(hire_month) FROM hired_in_month
    WHERE hire_month > h.hire_month
)
ORDER BY h.hire_month
""")'''),
    DIVIDER,

    section(5, "Pattern 5 — Self-referential (org chart)",
        "Manager hierarchies, category trees — use self join or recursive CTE."),
    *example('''# Find all employees under manager Alice (emp_id=1) at any depth
sql("""
WITH RECURSIVE reports AS (
    -- Base: direct reports to Alice
    SELECT emp_id, first_name, manager_id, 1 AS depth
    FROM employees WHERE manager_id = 1

    UNION ALL

    -- Recursive: their reports
    SELECT e.emp_id, e.first_name, e.manager_id, r.depth + 1
    FROM employees e JOIN reports r ON e.manager_id = r.emp_id
)
SELECT emp_id, first_name, depth
FROM reports
ORDER BY depth, emp_id
""")'''),
    *example('''# Classic LeetCode patterns
print("=== Customers who bought product A and B ===")
sql("""
SELECT customer_id FROM orders WHERE product_id = 1
INTERSECT
SELECT customer_id FROM orders WHERE product_id = 4
""")
print()

print("=== Employees earning more than manager ===")
sql("""
SELECT e.first_name AS employee, e.salary AS emp_sal,
       m.first_name AS manager,  m.salary AS mgr_sal
FROM employees e
JOIN employees m ON e.manager_id = m.emp_id
WHERE e.salary > m.salary
""")
print()

print("=== Department with highest average salary ===")
sql("""
SELECT d.dept_name, ROUND(AVG(e.salary), 0) AS avg_salary
FROM employees e JOIN departments d ON e.dept_id = d.dept_id
GROUP BY d.dept_id, d.dept_name
ORDER BY avg_salary DESC
LIMIT 1
""")'''),

    tricks([
        "Top-N per group: always reach for `ROW_NUMBER()` / `DENSE_RANK()` OVER PARTITION BY.",
        "Second highest without window: `MAX(col) WHERE col < (SELECT MAX(col) FROM t)` — works anywhere.",
        "Dedup pattern: `WHERE id NOT IN (SELECT MIN(id) FROM t GROUP BY key)` — delete all but min.",
        "Self-join for pairs: `FROM t a JOIN t b ON a.id < b.id AND a.dept = b.dept` — no duplicate pairs.",
        "When asked for 'each customer's most recent order', that's top-1 per group.",
    ]),

    facts([
        "Top-N per group appears in over 60% of data engineering / analyst SQL interviews.",
        "LeetCode has 200+ SQL problems — practicing the top 50 covers 90% of interview patterns.",
        "The 'Employee and Manager' self-join problem is on LeetCode #181 and asked at Google, Meta, Amazon.",
        "DENSE_RANK() is preferred over RANK() for 'Nth highest' — ties don't create gaps in the ranking.",
    ]),

    pitfalls([
        "ROW_NUMBER for top-N: ties are broken arbitrarily — use DENSE_RANK if ties should share the same rank.",
        "Dedup DELETE without backup: always SELECT the rows first to verify before executing DELETE.",
        "Nth highest with OFFSET: `LIMIT 1 OFFSET n-1` — but returns NULL if fewer than n rows exist.",
        "Self-join for managers: must use LEFT JOIN to include employees with no manager (top-level).",
    ]),

    *practice(
        warmup=[
            "Find the highest-paid employee in each department.",
            "Find the second most expensive product.",
        ],
        core=[
            "Find all customers who placed more than 2 orders.",
            "Find employees who are also managers (have someone reporting to them).",
            "Find the department with the most employees.",
            "Find products that were never ordered.",
        ],
        challenge=[
            "Find the 3rd highest salary without using window functions.",
            "Write a query that finds all employees who were hired in the same month as another employee.",
        ],
    ),
    solutions("""
# Highest paid per department
sql('''
    WITH rk AS (
        SELECT first_name, dept_id, salary,
               ROW_NUMBER() OVER (PARTITION BY dept_id ORDER BY salary DESC) AS rn
        FROM employees
    )
    SELECT first_name, dept_id, salary FROM rk WHERE rn = 1 ORDER BY dept_id
''')

# Second most expensive product
sql('''
    SELECT product_name, price FROM products
    WHERE price < (SELECT MAX(price) FROM products)
    ORDER BY price DESC LIMIT 1
''')

# Employees who are managers
sql('''
    SELECT DISTINCT m.emp_id, m.first_name
    FROM employees m
    JOIN employees e ON e.manager_id = m.emp_id
    ORDER BY m.emp_id
''')

# 3rd highest salary (no window functions)
sql('''
    SELECT DISTINCT salary FROM employees e1
    WHERE 2 = (SELECT COUNT(DISTINCT salary) FROM employees e2
               WHERE e2.salary > e1.salary)
''')
"""),

    quiz([
        ("Most common SQL interview pattern?", "Top-N per group — 'find top 2 products per category', 'highest-paid employee per department'. Solution: ROW_NUMBER() or DENSE_RANK() OVER (PARTITION BY group ORDER BY metric DESC) with WHERE rank <= N."),
        ("DENSE_RANK vs ROW_NUMBER for interview problems?", "Use DENSE_RANK for 'Nth highest value' — ties get the same rank so rank=2 reliably means second highest. ROW_NUMBER breaks ties arbitrarily — may skip actual values."),
        ("How to find duplicates?", "GROUP BY the key columns, HAVING COUNT(*) > 1. To see the rows: WHERE key IN (SELECT key FROM t GROUP BY key HAVING COUNT(*) > 1)."),
        ("How to delete duplicate rows keeping one?", "DELETE FROM t WHERE id NOT IN (SELECT MIN(id) FROM t GROUP BY duplicate_key). Always verify with SELECT first."),
    ]),

    recap([
        "Top-N per group: ROW_NUMBER/DENSE_RANK OVER (PARTITION BY grp ORDER BY metric) WHERE rk <= N.",
        "Nth highest: MAX(col) WHERE col < (SELECT MAX(col) FROM t) — repeat subqueries for deeper N.",
        "Duplicates: GROUP BY key HAVING COUNT(*) > 1. Delete: keep MIN(id) per group.",
        "Self-referential: self join (e JOIN e AS mgr ON e.mgr_id = mgr.emp_id) or recursive CTE.",
    ]),

    next_lesson("20", "Mega Practice"),
])


# =============================================================================
# 20 — Mega Practice
# =============================================================================
build_notebook("20_Mega_Practice.ipynb", [
    banner("20", "Mega Practice",
           "30+ real-world SQL challenges — e-commerce analytics, HR reporting, and interview-style queries.",
           learn=[
               "E-commerce analytics — revenue, customers, products",
               "HR reporting — headcount, salary analysis, tenure",
               "Time-series analysis — trends, cohorts, retention",
               "Performance optimization — writing efficient queries",
               "Combining all SQL concepts in complex multi-step queries",
               "Interview simulation — timed problem solving",
           ],
           prereq=["SQL Interview Patterns"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "E-commerce analytics",
        "Real-world e-commerce reporting queries."),
    *example('''print("Challenge set 1: E-commerce analytics")
print("Try each query before expanding solutions!")
print()

# Problem 1: Revenue by product category with % of total
sql("""
WITH cat_rev AS (
    SELECT p.category, SUM(o.quantity * p.price) AS revenue
    FROM orders o JOIN products p ON o.product_id = p.product_id
    GROUP BY p.category
),
total AS (SELECT SUM(revenue) AS grand FROM cat_rev)
SELECT
    cr.category,
    ROUND(cr.revenue, 2) AS revenue,
    ROUND(100.0 * cr.revenue / t.grand, 1) AS pct_share
FROM cat_rev cr, total t
ORDER BY revenue DESC
""")'''),
    *example('''# Problem 2: Customer lifetime value (CLV) — total spend per customer
sql("""
SELECT
    c.name,
    c.country,
    c.join_date,
    COUNT(DISTINCT o.order_id)              AS orders,
    ROUND(SUM(o.quantity * p.price), 2)     AS total_spend,
    ROUND(SUM(o.quantity * p.price) / COUNT(DISTINCT o.order_id), 2) AS avg_order_value
FROM customers c
JOIN orders o    ON c.customer_id = o.customer_id
JOIN products p  ON o.product_id  = p.product_id
GROUP BY c.customer_id, c.name, c.country, c.join_date
ORDER BY total_spend DESC
""")'''),
    *example('''# Problem 3: Product performance — sold units, revenue, and inventory days
sql("""
SELECT
    p.product_name,
    p.category,
    p.stock                                      AS current_stock,
    COALESCE(SUM(o.quantity), 0)                 AS units_sold,
    ROUND(COALESCE(SUM(o.quantity * p.price),0),2) AS revenue,
    CASE
        WHEN COALESCE(SUM(o.quantity),0) = 0 THEN 'No sales'
        ELSE CAST(ROUND(p.stock / (COALESCE(SUM(o.quantity),0.001) / 6.0), 0) AS TEXT) || ' months stock'
    END AS inventory_runway
FROM products p
LEFT JOIN orders o ON p.product_id = o.product_id
GROUP BY p.product_id, p.product_name, p.category, p.stock, p.price
ORDER BY revenue DESC
""")'''),
    DIVIDER,

    section(2, "HR analytics",
        "Human resources reporting and salary analysis."),
    *example('''# Problem 4: Headcount and salary band distribution per department
sql("""
SELECT
    d.dept_name,
    COUNT(e.emp_id)                                                            AS headcount,
    ROUND(AVG(e.salary), 0)                                                    AS avg_salary,
    MIN(e.salary)                                                               AS min_salary,
    MAX(e.salary)                                                               AS max_salary,
    SUM(CASE WHEN e.salary < 60000  THEN 1 ELSE 0 END)                         AS junior,
    SUM(CASE WHEN e.salary BETWEEN 60000 AND 79999 THEN 1 ELSE 0 END)          AS mid,
    SUM(CASE WHEN e.salary >= 80000  THEN 1 ELSE 0 END)                         AS senior
FROM employees e
JOIN departments d ON e.dept_id = d.dept_id
GROUP BY d.dept_id, d.dept_name
ORDER BY avg_salary DESC
""")'''),
    *example('''# Problem 5: Manager span of control (how many direct reports)
sql("""
SELECT
    m.emp_id,
    m.first_name || ' ' || m.last_name  AS manager_name,
    d.dept_name,
    COUNT(e.emp_id) AS direct_reports,
    ROUND(AVG(e.salary), 0)             AS team_avg_salary
FROM employees m
JOIN employees e    ON e.manager_id = m.emp_id
JOIN departments d  ON m.dept_id = d.dept_id
GROUP BY m.emp_id, m.first_name, m.last_name, d.dept_name
ORDER BY direct_reports DESC
""")'''),
    *example('''# Problem 6: Salary percentile and comparison to department and company averages
sql("""
SELECT
    e.first_name,
    d.dept_name,
    e.salary,
    ROUND(AVG(e.salary) OVER (PARTITION BY e.dept_id), 0)     AS dept_avg,
    ROUND(AVG(e.salary) OVER (), 0)                            AS company_avg,
    NTILE(4) OVER (ORDER BY e.salary)                          AS salary_quartile,
    DENSE_RANK() OVER (ORDER BY e.salary DESC)                 AS company_rank
FROM employees e
JOIN departments d ON e.dept_id = d.dept_id
ORDER BY e.salary DESC
""")'''),
    DIVIDER,

    section(3, "Time-series and cohort analysis",
        "Track trends, cohorts, and customer retention over time."),
    *example('''# Problem 7: Monthly acquisition and revenue trend
sql("""
WITH monthly AS (
    SELECT
        strftime('%Y-%m', o.order_date)               AS month,
        COUNT(DISTINCT o.customer_id)                  AS active_customers,
        COUNT(o.order_id)                              AS orders,
        ROUND(SUM(o.quantity * p.price), 2)            AS revenue
    FROM orders o
    JOIN products p ON o.product_id = p.product_id
    GROUP BY month
)
SELECT
    month,
    active_customers,
    orders,
    revenue,
    ROUND(AVG(revenue) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS revenue_ma3
FROM monthly
ORDER BY month
""")'''),
    *example('''# Problem 8: New vs returning customers per month
sql("""
WITH first_order AS (
    SELECT customer_id, MIN(order_date) AS first_order_date
    FROM orders
    GROUP BY customer_id
),
monthly_orders AS (
    SELECT
        o.customer_id,
        strftime('%Y-%m', o.order_date) AS order_month,
        CASE
            WHEN strftime('%Y-%m', o.order_date) = strftime('%Y-%m', fo.first_order_date)
            THEN 'new' ELSE 'returning'
        END AS customer_type
    FROM orders o
    JOIN first_order fo ON o.customer_id = fo.customer_id
)
SELECT
    order_month,
    SUM(CASE WHEN customer_type='new'       THEN 1 ELSE 0 END) AS new_customers,
    SUM(CASE WHEN customer_type='returning' THEN 1 ELSE 0 END) AS returning_orders
FROM monthly_orders
GROUP BY order_month
ORDER BY order_month
""")'''),
    DIVIDER,

    section(4, "Advanced multi-step problems",
        "Complex challenges combining multiple SQL concepts."),
    *example('''# Problem 9: Identify 'whale' customers (top 20% by spend)
sql("""
WITH cust_spend AS (
    SELECT o.customer_id, SUM(o.quantity * p.price) AS spend
    FROM orders o JOIN products p ON o.product_id = p.product_id
    GROUP BY o.customer_id
),
cust_ntile AS (
    SELECT customer_id, spend,
           NTILE(5) OVER (ORDER BY spend DESC) AS quintile
    FROM cust_spend
)
SELECT c.name, ROUND(cn.spend, 2) AS total_spend, cn.quintile,
       CASE cn.quintile WHEN 1 THEN 'Whale' WHEN 2 THEN 'High' ELSE 'Standard' END AS tier
FROM cust_ntile cn JOIN customers c ON cn.customer_id = c.customer_id
ORDER BY cn.spend DESC
""")'''),
    *example('''# Problem 10: Product basket analysis — frequently bought together
sql("""
SELECT
    a.product_id AS product_a,
    b.product_id AS product_b,
    COUNT(*) AS bought_together
FROM orders a
JOIN orders b
    ON a.customer_id = b.customer_id
    AND a.product_id < b.product_id
GROUP BY a.product_id, b.product_id
HAVING bought_together >= 2
ORDER BY bought_together DESC
""")'''),

    tricks([
        "Always break complex problems into CTEs — one CTE per logical step.",
        "For 'per group' metrics, reach for window functions first.",
        "Validate query results with a quick COUNT(*) or sanity check row.",
        "Test with WHERE LIMIT 10 first, then remove the LIMIT for final run.",
        "Comment your CTEs: `-- Step 1: calculate revenue per customer`.",
    ]),

    facts([
        "E-commerce analytics at Amazon: thousands of SQL queries per second on Redshift.",
        "Cohort analysis — tracking customers by their join month — is standard in SaaS metrics.",
        "The 'Whale customer' (top 20% by spend = 80% of revenue) pattern follows Pareto's principle.",
        "SQL is still the primary tool for ad-hoc analysis even in companies with large ML teams.",
    ]),

    pitfalls([
        "Complex queries: build and test one CTE at a time, not the whole query at once.",
        "Revenue calculations: always join the right tables — missing a JOIN multiplies rows.",
        "Cohort analysis: use the customer's FIRST order date to define their cohort, not join date.",
        "Basket analysis: the self-join `a.product_id < b.product_id` prevents duplicate pairs — don't omit it.",
    ]),

    *practice(
        warmup=[
            "Show total revenue and number of orders for the entire dataset.",
            "List all employees sorted by tenure (longest serving first).",
        ],
        core=[
            "Find the best-selling product per category (most units sold).",
            "Find customers who placed orders in every month that had any orders.",
            "Show each department's payroll as a percentage of the total company payroll.",
            "Find the product with the highest revenue-to-stock ratio.",
        ],
        challenge=[
            "Compute the 30-day rolling revenue for each day in the dataset.",
            "Build a full cohort retention table: rows = cohort (month), columns = months since cohort (0-5), values = number of active customers.",
            "Find 'power users': customers who are in the top 25% by both order count AND total spend.",
        ],
    ),
    solutions("""
# Best-selling per category
sql('''
    WITH prod_sales AS (
        SELECT p.product_id, p.product_name, p.category,
               SUM(o.quantity) AS units_sold,
               ROW_NUMBER() OVER (PARTITION BY p.category ORDER BY SUM(o.quantity) DESC) AS rk
        FROM products p LEFT JOIN orders o ON p.product_id = o.product_id
        GROUP BY p.product_id, p.product_name, p.category
    )
    SELECT category, product_name, units_sold FROM prod_sales WHERE rk = 1 ORDER BY category
''')

# Department payroll %
sql('''
    WITH dept_pay AS (
        SELECT dept_id, SUM(salary) AS payroll FROM employees GROUP BY dept_id
    ),
    total AS (SELECT SUM(payroll) AS grand FROM dept_pay)
    SELECT d.dept_name, ROUND(dp.payroll,0) AS payroll,
           ROUND(100.0*dp.payroll/t.grand,1) AS pct
    FROM dept_pay dp JOIN departments d ON dp.dept_id=d.dept_id, total t
    ORDER BY pct DESC
''')

# Power users: top 25% in both spend and order count
sql('''
    WITH metrics AS (
        SELECT o.customer_id,
               COUNT(*) AS order_cnt,
               SUM(o.quantity * p.price) AS spend
        FROM orders o JOIN products p ON o.product_id = p.product_id
        GROUP BY o.customer_id
    ),
    ranked AS (
        SELECT customer_id,
               NTILE(4) OVER (ORDER BY order_cnt DESC) AS ord_quartile,
               NTILE(4) OVER (ORDER BY spend DESC) AS spend_quartile
        FROM metrics
    )
    SELECT c.name, m.order_cnt, ROUND(m.spend,2) AS spend
    FROM ranked r
    JOIN customers c ON r.customer_id = c.customer_id
    JOIN metrics m ON r.customer_id = m.customer_id
    WHERE r.ord_quartile = 1 AND r.spend_quartile = 1
    ORDER BY m.spend DESC
''')
"""),

    quiz([
        ("How do you structure a complex SQL query?", "Break it into CTEs (WITH clauses). Each CTE = one logical step. Name CTEs clearly. Test each CTE independently before combining. Final SELECT assembles the result."),
        ("How to compute a 30-day rolling average?", "Window function with ROWS BETWEEN 29 PRECEDING AND CURRENT ROW: `AVG(metric) OVER (ORDER BY date ROWS BETWEEN 29 PRECEDING AND CURRENT ROW)`. Requires one row per day."),
        ("What is cohort analysis?", "Group users by their acquisition period (e.g., the month they first ordered). Then track how many from each cohort are still active in subsequent months. Reveals retention patterns."),
        ("What is basket analysis?", "Find items frequently bought together. Self-join orders: `orders a JOIN orders b ON a.customer_id = b.customer_id AND a.product_id < b.product_id` — count co-occurrences."),
    ]),

    recap([
        "E-commerce analytics: CLV, revenue by category, product performance, cohort retention.",
        "HR analytics: headcount by salary band, manager span, percentile rankings.",
        "Time-series: running totals, moving averages, new vs returning customer splits.",
        "Advanced: whale customers, basket analysis, multi-step CTEs for complex problems.",
    ]),

    md("---\n\n## 🎓 Course Complete!\n\n"
       "You've completed all 21 SQL notebooks. You can now:  \n\n"
       "- Query and analyse data from any SQL database  \n"
       "- Write complex analytical queries with window functions and CTEs  \n"
       "- Optimise queries with indexes and execution plan analysis  \n"
       "- Solve LeetCode and interview SQL problems confidently  \n"
       "- Design normalised databases with proper constraints  \n\n"
       "**Next steps:**  \n"
       "- Practice on [LeetCode SQL](https://leetcode.com/problemset/database/)  \n"
       "- Explore PostgreSQL (richer types, functions, full ANSI SQL)  \n"
       "- Learn BigQuery or Snowflake for cloud-scale analytics  \n"
       "- Build a real project: load CSV data into SQLite and analyse it  \n"),
])

print(f"\nSQL Part 3 (lessons 15-20) built in {ROOT.resolve()}")
