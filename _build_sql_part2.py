"""SQL notebooks Part 2 — lessons 08-14 (string functions, date/time, NULL/CASE, design, indexes, transactions, advanced aggregations)."""
from _sql_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, SETUP_CELL, ROOT,
)

# =============================================================================
# 08 — String Functions
# =============================================================================
build_notebook("08_String_Functions.ipynb", [
    banner("08", "String Functions",
           "Manipulate text — UPPER, LOWER, SUBSTR, REPLACE, TRIM, and pattern matching.",
           learn=[
               "Case conversion: UPPER, LOWER",
               "TRIM, LTRIM, RTRIM — remove whitespace or chars",
               "SUBSTR — extract substrings",
               "INSTR — find substring position",
               "REPLACE — substitute text",
               "LENGTH and string concatenation with ||",
               "LIKE and GLOB pattern matching",
           ],
           prereq=["Window Functions"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Case conversion and trimming",
        "**UPPER/LOWER**: convert case.  **TRIM**: strip leading/trailing characters (default: spaces)."),
    *example('''# Case conversion
sql("""
SELECT
    first_name,
    UPPER(first_name)                    AS upper_name,
    LOWER(last_name)                     AS lower_name,
    UPPER(first_name) || ' ' || UPPER(last_name) AS formal_name
FROM employees
LIMIT 5
""")'''),
    *example('''# TRIM variants — strip spaces or specific characters
sql("""
SELECT
    '  hello  '                        AS raw,
    TRIM('  hello  ')                  AS trimmed,
    LTRIM('  hello  ')                 AS ltrimmed,
    RTRIM('  hello  ')                 AS rtrimmed,
    TRIM('xxxhelloxxx', 'x')           AS custom_trim
""")'''),
    DIVIDER,

    section(2, "SUBSTR and INSTR",
        "**SUBSTR(str, start, length)**: extract substring.  **INSTR(str, needle)**: find position (1-based, 0 if not found)."),
    *example('''# Extract parts of strings
sql("""
SELECT
    hire_date,
    SUBSTR(hire_date, 1, 4) AS year,
    SUBSTR(hire_date, 6, 2) AS month,
    SUBSTR(hire_date, 9, 2) AS day
FROM employees
LIMIT 6
""")'''),
    *example('''# INSTR — find position of a character
sql("""
SELECT
    email,
    INSTR(email, '@')                              AS at_position,
    SUBSTR(email, 1, INSTR(email,'@')-1)           AS username,
    SUBSTR(email, INSTR(email,'@')+1)              AS domain
FROM customers
""")'''),
    DIVIDER,

    section(3, "REPLACE and LENGTH",
        "**REPLACE(str, old, new)**: substitute text.  **LENGTH(str)**: number of characters."),
    *example('''# Replace and measure strings
sql("""
SELECT
    email,
    REPLACE(email, '@example.com', '@company.org')  AS new_email,
    LENGTH(email)                                    AS email_length,
    LENGTH(first_name || last_name)                  AS name_chars
FROM employees e
JOIN customers c ON c.customer_id = e.emp_id
LIMIT 5
""")
print()

# Practical: count vowels (pattern)
sql("""
SELECT
    first_name,
    LENGTH(first_name)
        - LENGTH(REPLACE(LOWER(first_name),'a',''))
        - LENGTH(REPLACE(LOWER(first_name),'e',''))
        - LENGTH(REPLACE(LOWER(first_name),'i',''))
        - LENGTH(REPLACE(LOWER(first_name),'o',''))
        - LENGTH(REPLACE(LOWER(first_name),'u','')) AS vowel_count
FROM employees
ORDER BY vowel_count DESC
""")'''),
    DIVIDER,

    section(4, "LIKE and GLOB pattern matching",
        "**LIKE**: case-insensitive in SQLite, `%`=any chars, `_`=one char.  \n"
        "**GLOB**: case-sensitive, `*`=any chars, `?`=one char."),
    *example('''# LIKE examples
sql("""
SELECT product_name, category
FROM products
WHERE product_name LIKE '%Book%'
   OR product_name LIKE '%Guide%'
""")
print()

# GLOB (case-sensitive, Unix-style wildcards)
sql("""
SELECT first_name FROM employees
WHERE first_name GLOB '[AEIOU]*'
""")
print()

# Finding emails from specific domains
sql("""
SELECT name, email
FROM customers
WHERE email LIKE '%@example.com'
""")'''),
    DIVIDER,

    section(5, "String formatting with PRINTF",
        "**PRINTF(format, args...)**: C-style string formatting."),
    *example('''# Format numbers and strings
sql("""
SELECT
    first_name,
    salary,
    PRINTF('$%,.2f', salary)           AS formatted_salary,
    PRINTF('%-12s %s', first_name, last_name) AS padded_name
FROM employees
ORDER BY salary DESC
LIMIT 5
""")'''),

    tricks([
        "`INSTR(email,'@')` lets you split email into username and domain without regex.",
        "Count substring occurrences: `(LENGTH(col) - LENGTH(REPLACE(col,'x',''))) / LENGTH('x')`.",
        "**GLOB** is case-sensitive; **LIKE** is case-insensitive in SQLite (for ASCII). Use GLOB for case-sensitive matching.",
        "`PRINTF('%05d', emp_id)` — zero-pad numbers for sortable IDs.",
        "String comparison in ORDER BY: SQLite sorts text by byte value (ASCII order).",
    ]),

    facts([
        "SQLite stores text as UTF-8 by default — LENGTH() counts characters, not bytes.",
        "PostgreSQL has 50+ string functions including REGEXP_REPLACE and REGEXP_MATCH.",
        "MySQL CONCAT() is equivalent to SQLite's `||` — the SQL standard is `||`.",
        "Regular expressions are not part of standard SQL — each database adds its own extension.",
    ]),

    pitfalls([
        "SUBSTR start index is 1-based in SQL — not 0-based like Python strings.",
        "LIKE '%pattern%' cannot use a B-tree index — it's always a full scan.",
        "TRIM removes characters from BOTH ends — it's not 'remove first/last character'.",
        "NULL propagation: `'prefix' || NULL` returns NULL — use COALESCE to guard.",
    ]),

    *practice(
        warmup=[
            "Convert all employee last names to uppercase.",
            "Extract the year from each employee's hire_date.",
            "Find all customers whose name contains exactly 4 characters in their first name.",
        ],
        core=[
            "Extract the username (before @) and domain (after @) from customer emails.",
            "Find all products whose name length is greater than 8 characters.",
            "Build a full address string: city || ', ' || country for each customer.",
            "Replace 'Electronics' with 'Tech' in the products category column.",
        ],
        challenge=[
            "Rank employees by the length of their first name (longest first). For ties, sort alphabetically.",
            "Find customers whose email domain appears more than once.",
        ],
    ),
    solutions("""
# Extract username and domain
sql('''
    SELECT name,
           SUBSTR(email, 1, INSTR(email,'@')-1) AS username,
           SUBSTR(email, INSTR(email,'@')+1)     AS domain
    FROM customers
''')

# Products name length > 8
sql("SELECT product_name, LENGTH(product_name) AS len FROM products WHERE LENGTH(product_name) > 8 ORDER BY len DESC")

# Email domain frequency
sql('''
    SELECT SUBSTR(email, INSTR(email,'@')+1) AS domain, COUNT(*) AS cnt
    FROM customers
    GROUP BY domain
    HAVING cnt > 1
''')
"""),

    quiz([
        ("SUBSTR start index — 0-based or 1-based?", "1-based in SQL. SUBSTR('hello', 1, 3) returns 'hel'. Index 1 is the first character."),
        ("LIKE vs GLOB in SQLite?", "LIKE is case-insensitive for ASCII, uses % and _. GLOB is case-sensitive, uses * and ? (Unix glob). Prefer GLOB when case sensitivity matters."),
        ("How to concatenate strings in SQL?", "Standard SQL uses || operator: first_name || ' ' || last_name. MySQL uses CONCAT(). PostgreSQL supports both."),
        ("Does REPLACE modify the original data?", "No — REPLACE() returns a new string. It doesn't modify the table. Use UPDATE ... SET col = REPLACE(col, ...) to actually update data."),
    ]),

    recap([
        "UPPER/LOWER: case conversion. TRIM/LTRIM/RTRIM: strip whitespace or characters.",
        "SUBSTR(str, start, len): extract; INSTR(str, needle): find position (1-based).",
        "REPLACE(str, old, new): substitute; LENGTH(str): character count.",
        "LIKE: case-insensitive wildcards (%, _). GLOB: case-sensitive (*, ?).",
    ]),

    next_lesson("09", "Date and Time"),
])


# =============================================================================
# 09 — Date and Time
# =============================================================================
build_notebook("09_Date_Time.ipynb", [
    banner("09", "Date and Time",
           "Work with dates in SQLite — formatting, arithmetic, and relative date queries.",
           learn=[
               "DATE, TIME, DATETIME, JULIANDAY functions",
               "strftime — flexible date formatting",
               "Date arithmetic with modifiers",
               "Extracting parts: year, month, day, weekday",
               "Relative dates: 'now', intervals",
               "Calculating date differences",
           ],
           prereq=["String Functions"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Core date functions",
        "SQLite stores dates as TEXT ('YYYY-MM-DD'). Built-in functions parse and manipulate them."),
    *example('''# Get current date/time
sql("""
SELECT
    DATE('now')                AS today,
    TIME('now')                AS current_time,
    DATETIME('now')            AS now_full,
    JULIANDAY('now')           AS julian_day
""")'''),
    *example('''# Parse and display hire dates
sql("""
SELECT
    first_name,
    hire_date,
    DATE(hire_date)            AS parsed_date,
    JULIANDAY('now') - JULIANDAY(hire_date)   AS days_employed,
    CAST((JULIANDAY('now') - JULIANDAY(hire_date)) / 365.25 AS INTEGER) AS years
FROM employees
ORDER BY hire_date
LIMIT 6
""")'''),
    DIVIDER,

    section(2, "strftime — flexible formatting",
        "`strftime(format, date)` extracts and formats date parts.  \n\n"
        "| Code | Meaning | Example |\n"
        "|------|---------|--------|\n"
        "| %Y | 4-digit year | 2023 |\n"
        "| %m | Month 01-12 | 03 |\n"
        "| %d | Day 01-31 | 15 |\n"
        "| %H | Hour 00-23 | 14 |\n"
        "| %w | Weekday 0=Sun | 2 |\n"
        "| %j | Day of year | 074 |\n"
        "| %W | Week of year | 11 |"),
    *example('''# Extract date components
sql("""
SELECT
    hire_date,
    strftime('%Y', hire_date)  AS year,
    strftime('%m', hire_date)  AS month,
    strftime('%d', hire_date)  AS day,
    strftime('%w', hire_date)  AS weekday,
    CASE strftime('%w', hire_date)
        WHEN '0' THEN 'Sunday'    WHEN '1' THEN 'Monday'
        WHEN '2' THEN 'Tuesday'   WHEN '3' THEN 'Wednesday'
        WHEN '4' THEN 'Thursday'  WHEN '5' THEN 'Friday'
        WHEN '6' THEN 'Saturday'
    END AS weekday_name
FROM employees
LIMIT 6
""")'''),
    *example('''# Orders by month
sql("""
SELECT
    strftime('%Y-%m', order_date) AS month,
    COUNT(*)  AS orders,
    SUM(quantity) AS total_units
FROM orders
GROUP BY month
ORDER BY month
""")'''),
    DIVIDER,

    section(3, "Date arithmetic",
        "Use **modifiers** in date functions: `'+N days'`, `'-N months'`, `'start of month'`, etc."),
    *example('''# Add and subtract time intervals
sql("""
SELECT
    '2023-03-15'                                    AS base_date,
    DATE('2023-03-15', '+7 days')                   AS plus_7d,
    DATE('2023-03-15', '-1 month')                  AS minus_1mo,
    DATE('2023-03-15', '+1 year')                   AS plus_1yr,
    DATE('2023-03-15', 'start of month')            AS start_month,
    DATE('2023-03-15', 'start of year')             AS start_year,
    DATE('2023-03-15', '+1 month', '-1 day')        AS end_month
""")'''),
    *example('''# Employees hired in the last 4 years (relative to sample data ~2023)
sql("""
SELECT first_name, hire_date,
       CAST((JULIANDAY('2024-01-01') - JULIANDAY(hire_date)) / 365.25 AS INTEGER) AS years_ago
FROM employees
WHERE hire_date >= DATE('2024-01-01', '-4 years')
ORDER BY hire_date DESC
""")'''),
    DIVIDER,

    section(4, "Date differences and business logic",
        "Calculate days between dates, find weekday patterns, and filter by date ranges."),
    *example('''# Days since each order; orders in first half of 2023
sql("""
SELECT
    order_id,
    order_date,
    status,
    CAST(JULIANDAY('2024-01-01') - JULIANDAY(order_date) AS INTEGER) AS days_old
FROM orders
WHERE order_date BETWEEN '2023-01-01' AND '2023-06-30'
ORDER BY days_old DESC
""")'''),
    *example('''# Tenure bucket per employee
sql("""
SELECT
    first_name,
    hire_date,
    CAST((JULIANDAY('2024-01-01') - JULIANDAY(hire_date))/365.25 AS INTEGER) AS tenure_yrs,
    CASE
        WHEN (JULIANDAY('2024-01-01') - JULIANDAY(hire_date))/365.25 < 2  THEN 'New (< 2yr)'
        WHEN (JULIANDAY('2024-01-01') - JULIANDAY(hire_date))/365.25 < 5  THEN 'Mid (2-5yr)'
        ELSE 'Senior (5yr+)'
    END AS tenure_bucket
FROM employees
ORDER BY tenure_yrs DESC
""")'''),

    tricks([
        "`JULIANDAY(d2) - JULIANDAY(d1)` gives fractional days between two dates — most portable.",
        "`strftime('%Y-%m', order_date)` is the cleanest way to group by month.",
        "`DATE('now', 'start of month', '-1 month')` — first day of last month.",
        "`DATE('now', 'start of month', '+1 month', '-1 day')` — last day of current month.",
        "Store dates as TEXT 'YYYY-MM-DD' — this format sorts lexicographically correctly.",
    ]),

    facts([
        "SQLite has no native DATE type — dates are stored as TEXT, REAL (Julian), or INTEGER (Unix epoch).",
        "Julian Day 0 = Jan 1, 4713 BC noon GMT — used in astronomy and by SQLite internally.",
        "PostgreSQL has 13 date/time functions and full timezone support; SQLite has ~8 (no TZ).",
        "SQL Server has DATEDIFF(); PostgreSQL uses date subtraction (date2 - date1); SQLite uses JULIANDAY.",
    ]),

    pitfalls([
        "SQLite dates must be in 'YYYY-MM-DD' format for date functions to work — other formats return NULL.",
        "`DATE('now')` uses UTC — results may differ from local time depending on server location.",
        "strftime('%m', ...) returns '01'-'12' (string, with leading zero) — cast to INTEGER for arithmetic.",
        "DATE arithmetic with months: `DATE('2023-01-31', '+1 month')` = '2023-02-28' (clamped to last day).",
    ]),

    *practice(
        warmup=[
            "Extract the year from every order's order_date.",
            "Find orders placed in January 2023.",
            "Calculate how many days ago each order was placed (from 2024-01-01).",
        ],
        core=[
            "Count orders by month — show month, count, ordered chronologically.",
            "Find employees hired more than 3 years before 2024-01-01.",
            "Show employees with their tenure in years and a 'New/Mid/Senior' bucket.",
            "Find which day of the week (Monday-Sunday) has the most orders.",
        ],
        challenge=[
            "For each month in 2023, show orders placed and cumulative orders year-to-date.",
            "Find the average time (in days) between a customer's first and last order.",
        ],
    ),
    solutions("""
# Orders by month
sql('''
    SELECT strftime('%Y-%m', order_date) AS month, COUNT(*) AS orders
    FROM orders
    GROUP BY month ORDER BY month
''')

# Employees hired > 3 years ago
sql('''
    SELECT first_name, hire_date
    FROM employees
    WHERE hire_date <= DATE('2024-01-01', '-3 years')
    ORDER BY hire_date
''')

# Day-of-week order pattern
sql('''
    SELECT
        CASE strftime('%w', order_date)
            WHEN '0' THEN 'Sunday'   WHEN '1' THEN 'Monday'
            WHEN '2' THEN 'Tuesday'  WHEN '3' THEN 'Wednesday'
            WHEN '4' THEN 'Thursday' WHEN '5' THEN 'Friday'
            ELSE 'Saturday'
        END AS weekday,
        COUNT(*) AS orders
    FROM orders
    GROUP BY strftime('%w', order_date)
    ORDER BY orders DESC
''')

# Avg days between first and last order per customer
sql('''
    SELECT c.name,
           MIN(o.order_date) AS first_order,
           MAX(o.order_date) AS last_order,
           CAST(JULIANDAY(MAX(o.order_date)) - JULIANDAY(MIN(o.order_date)) AS INTEGER) AS span_days
    FROM orders o JOIN customers c ON o.customer_id = c.customer_id
    GROUP BY o.customer_id, c.name
    HAVING COUNT(*) > 1
    ORDER BY span_days DESC
''')
"""),

    quiz([
        ("How to calculate days between two dates in SQLite?", "JULIANDAY(date2) - JULIANDAY(date1). This returns a float; CAST to INTEGER for whole days. E.g. CAST(JULIANDAY('2024-01-01') - JULIANDAY(hire_date) AS INTEGER)."),
        ("What format should dates be stored in SQLite?", "TEXT in 'YYYY-MM-DD' format (ISO 8601). This format sorts lexicographically (alphabetically) = chronologically, and all date functions recognise it."),
        ("What does strftime('%Y-%m', date) return?", "A string like '2023-03' — year-month. Useful for GROUP BY month. Returns TEXT, not a date type."),
        ("DATE('now', '+1 month', '-1 day') — what does this give?", "Last day of the current month. '+1 month' moves to next month's same day, '-1 day' steps back one day."),
    ]),

    recap([
        "SQLite stores dates as TEXT ('YYYY-MM-DD') — all date functions work with this format.",
        "strftime('%Y-%m', date): extract formatted date parts. Useful for GROUP BY month.",
        "JULIANDAY(d2) - JULIANDAY(d1): number of days between dates — most reliable method.",
        "Date modifiers: '+7 days', '-1 month', 'start of year' — combine multiple in one call.",
    ]),

    next_lesson("10", "NULL and CASE"),
])


# =============================================================================
# 10 — NULL and CASE
# =============================================================================
build_notebook("10_NULL_and_CASE.ipynb", [
    banner("10", "NULL Handling and CASE Expressions",
           "Handle missing data gracefully and write conditional logic in SQL.",
           learn=[
               "IS NULL, IS NOT NULL",
               "COALESCE — first non-NULL value",
               "NULLIF — return NULL on match",
               "IFNULL — SQLite's two-argument NULL check",
               "CASE WHEN THEN ELSE END — if-then-else in SQL",
               "CASE in SELECT, WHERE, and ORDER BY",
           ],
           prereq=["Date and Time"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "NULL basics",
        "NULL means **unknown**. Any arithmetic or comparison with NULL returns NULL.  \n"
        "Only `IS NULL` and `IS NOT NULL` correctly test for NULL."),
    *example('''# NULL arithmetic — everything returns NULL
sql("""
SELECT
    NULL + 1          AS add_null,
    NULL * 100        AS mul_null,
    'hello' || NULL   AS concat_null,
    NULL = NULL       AS null_eq_null,
    NULL IS NULL      AS is_null_check
""")'''),
    *example('''# Count NULL vs non-NULL values
sql("""
SELECT
    COUNT(*)           AS total_rows,
    COUNT(manager_id)  AS has_manager,
    COUNT(*) - COUNT(manager_id) AS no_manager
FROM employees
""")'''),
    DIVIDER,

    section(2, "COALESCE and IFNULL",
        "**COALESCE(a, b, c, ...)**: returns first non-NULL value.  \n"
        "**IFNULL(a, b)**: SQLite shorthand — returns a if not NULL, else b."),
    *example('''# Replace NULL manager_id with a default label
sql("""
SELECT
    first_name,
    manager_id,
    COALESCE(CAST(manager_id AS TEXT), 'No manager') AS manager_label,
    IFNULL(CAST(manager_id AS TEXT), 'No manager')   AS mgr_ifnull
FROM employees
ORDER BY manager_id
""")'''),
    *example('''# COALESCE with multiple fallbacks
sql("""
SELECT
    first_name,
    COALESCE(CAST(manager_id AS TEXT), 'Direct to CEO') AS reports_to
FROM employees
WHERE dept_id = 1
""")'''),
    DIVIDER,

    section(3, "NULLIF",
        "**NULLIF(a, b)**: returns NULL if a = b, else returns a.  \n"
        "Useful to prevent divide-by-zero."),
    *example('''# Avoid divide-by-zero with NULLIF
sql("""
SELECT
    product_name,
    stock,
    price,
    ROUND(price / NULLIF(stock, 0), 4) AS price_per_unit
FROM products
ORDER BY price DESC
""")'''),
    *example('''# NULLIF to blank out placeholder values
sql("""
SELECT
    first_name,
    NULLIF(dept_id, 0) AS dept_or_null
FROM employees
LIMIT 5
""")'''),
    DIVIDER,

    section(4, "CASE WHEN — conditional logic",
        "Two forms:  \n"
        "- **Searched**: `CASE WHEN condition THEN val ... ELSE val END`  \n"
        "- **Simple**: `CASE expr WHEN val THEN result ... ELSE result END`"),
    *example('''# Salary bands using searched CASE
sql("""
SELECT
    first_name,
    salary,
    CASE
        WHEN salary >= 90000 THEN 'Executive'
        WHEN salary >= 75000 THEN 'Senior'
        WHEN salary >= 60000 THEN 'Mid-level'
        ELSE 'Junior'
    END AS salary_band
FROM employees
ORDER BY salary DESC
""")'''),
    *example('''# Simple CASE — department name lookup
sql("""
SELECT
    first_name,
    dept_id,
    CASE dept_id
        WHEN 1 THEN 'Engineering'
        WHEN 2 THEN 'Sales'
        WHEN 3 THEN 'Marketing'
        WHEN 4 THEN 'HR'
        WHEN 5 THEN 'Finance'
        ELSE 'Unknown'
    END AS dept_name
FROM employees
ORDER BY dept_id
""")'''),
    *example('''# CASE in ORDER BY — custom sort order
sql("""
SELECT first_name, dept_id, salary
FROM employees
ORDER BY
    CASE dept_id
        WHEN 1 THEN 1  -- Engineering first
        WHEN 5 THEN 2  -- Finance second
        ELSE 3
    END,
    salary DESC
""")'''),

    tricks([
        "`COALESCE(a, b, c)` works with any number of args — returns first non-NULL.",
        "`CASE` expressions can be nested — but keep to 2-3 levels max for readability.",
        "`NULLIF(val, 0)` is the cleanest way to prevent division-by-zero errors.",
        "Use CASE in GROUP BY for dynamic bucketing: `GROUP BY CASE WHEN sal>70k THEN 'high' ELSE 'low' END`.",
        "CASE can aggregate: `SUM(CASE WHEN status='completed' THEN 1 ELSE 0 END)` = conditional count.",
    ]),

    facts([
        "NULL was controversial in relational theory — Codd added it but Chris Date argued against it.",
        "PostgreSQL has `IS DISTINCT FROM` and `IS NOT DISTINCT FROM` — NULL-safe equality operators.",
        "Three-valued logic: SQL evaluates conditions as TRUE, FALSE, or UNKNOWN (for NULL).",
        "Oracle uses NVL() instead of IFNULL(); SQL Server uses ISNULL(). COALESCE is the ANSI standard.",
    ]),

    pitfalls([
        "`= NULL` always returns UNKNOWN, not TRUE — always use `IS NULL`.",
        "CASE evaluates conditions left to right — put more specific/frequent conditions first.",
        "COALESCE short-circuits — it won't evaluate later arguments if an earlier one is non-NULL.",
        "`AVG(col)` ignores NULLs — could give misleading results if NULLs mean 'zero', not 'unknown'.",
    ]),

    *practice(
        warmup=[
            "Show all employees. For those without a manager, display 'CEO' instead of NULL.",
            "Label each product as 'Cheap' (<$30), 'Mid' ($30-$300), or 'Expensive' (>$300).",
        ],
        core=[
            "Show order status with a friendly label: 'completed'→'Done', 'shipped'→'In Transit', 'pending'→'Waiting'.",
            "Count how many employees have a manager vs no manager.",
            "Use NULLIF to show NULL when an employee's salary equals 52000 (treat as data error).",
            "Create a 'seniority' column: < 3yr = 'Junior', 3-5yr = 'Mid', >5yr = 'Senior'.",
        ],
        challenge=[
            "Show each department's employee count broken down by salary band (Junior/Mid/Senior/Executive).",
            "For each product, show its price rank within the category and a 'Premium'/'Value' label based on whether it's above the category average.",
        ],
    ),
    solutions("""
# Manager display with COALESCE
sql('''
    SELECT first_name, COALESCE(CAST(manager_id AS TEXT), 'CEO') AS reports_to
    FROM employees ORDER BY manager_id
''')

# Product labels
sql('''
    SELECT product_name, price,
           CASE WHEN price < 30 THEN 'Cheap'
                WHEN price <= 300 THEN 'Mid'
                ELSE 'Expensive' END AS label
    FROM products ORDER BY price
''')

# Department breakdown by salary band
sql('''
    SELECT dept_id,
        SUM(CASE WHEN salary < 60000 THEN 1 ELSE 0 END) AS junior,
        SUM(CASE WHEN salary BETWEEN 60000 AND 74999 THEN 1 ELSE 0 END) AS mid,
        SUM(CASE WHEN salary BETWEEN 75000 AND 89999 THEN 1 ELSE 0 END) AS senior,
        SUM(CASE WHEN salary >= 90000 THEN 1 ELSE 0 END) AS executive
    FROM employees GROUP BY dept_id ORDER BY dept_id
''')
"""),

    quiz([
        ("What does COALESCE(NULL, NULL, 5, 3) return?", "5 — COALESCE returns the first non-NULL value. It evaluates left to right and short-circuits."),
        ("NULLIF use case?", "Returns NULL when the value equals a sentinel (NULLIF(x, 0) prevents divide-by-zero). Also nulls out placeholder values like 'N/A'."),
        ("Three-valued logic in SQL?", "SQL uses TRUE, FALSE, and UNKNOWN. NULL comparisons return UNKNOWN. Rows with UNKNOWN WHERE conditions are excluded (treated like FALSE)."),
        ("Difference between IFNULL and COALESCE?", "IFNULL(a, b) takes exactly 2 args (SQLite/MySQL). COALESCE(a, b, c, ...) is ANSI standard and accepts any number of args. Prefer COALESCE for portability."),
    ]),

    recap([
        "NULL = unknown. Any comparison with NULL returns UNKNOWN. Use IS NULL / IS NOT NULL.",
        "COALESCE(a, b, ...): first non-NULL. IFNULL(a, b): two-arg shorthand. Both handle missing values.",
        "NULLIF(a, b): returns NULL if a=b — prevents divide-by-zero and eliminates sentinel values.",
        "CASE WHEN ... THEN ... ELSE ... END: conditional logic in any SELECT clause.",
    ]),

    next_lesson("11", "Database Design"),
])


# =============================================================================
# 11 — Database Design
# =============================================================================
build_notebook("11_Database_Design.ipynb", [
    banner("11", "Database Design",
           "Normalization, DDL, constraints, and reading entity-relationship diagrams.",
           learn=[
               "First, second, and third normal forms (1NF, 2NF, 3NF)",
               "Primary keys, foreign keys, unique, and composite keys",
               "DDL: CREATE TABLE with all constraint types",
               "ALTER TABLE — add columns and constraints",
               "DROP TABLE and cascade rules",
               "Reading and designing entity-relationship diagrams",
           ],
           prereq=["NULL and CASE"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Normalization",
        "Normalization removes redundancy and ensures data integrity.  \n\n"
        "| Normal Form | Rule | Bad example | Fix |\n"
        "|-------------|------|-------------|-----|\n"
        "| 1NF | Atomic columns, no repeating groups | `phones = '555,666'` | Separate rows |\n"
        "| 2NF | No partial dependency (remove 1NF violations first) | `order_table: product_name` depends on product_id, not full key | Move to products table |\n"
        "| 3NF | No transitive dependency | `emp_table: dept_name` depends on dept_id, not emp_id | Move to departments table |"),
    *example('''# Our schema is in 3NF — verify by looking at dependencies
sql("""
SELECT sql FROM sqlite_master WHERE type='table' AND name='employees'
""")
print()
# dept_name is in departments, not employees — correct 3NF
# If employees had dept_name column, that would be a 3NF violation'''),
    DIVIDER,

    section(2, "Constraints",
        "Constraints enforce data integrity at the database level."),
    *example('''# Create a well-constrained table
conn.execute("DROP TABLE IF EXISTS projects")
conn.execute("""
CREATE TABLE projects (
    project_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    project_name TEXT    NOT NULL UNIQUE,
    budget       REAL    NOT NULL CHECK(budget > 0),
    dept_id      INTEGER NOT NULL REFERENCES departments(dept_id),
    start_date   TEXT    NOT NULL,
    status       TEXT    NOT NULL DEFAULT 'active'
                         CHECK(status IN ('active','completed','cancelled'))
)
""")
conn.commit()

# Test: valid insert
conn.execute("INSERT INTO projects (project_name, budget, dept_id, start_date) VALUES ('AI Platform', 150000, 1, '2023-01-15')")
conn.execute("INSERT INTO projects (project_name, budget, dept_id, start_date) VALUES ('Sales CRM', 80000, 2, '2023-03-01')")
conn.commit()
sql("SELECT * FROM projects")'''),
    *example('''# Constraint violations — see them in action
import sqlite3 as _sq

def try_sql(q):
    try:
        conn.execute(q)
        conn.commit()
        print(f"OK: {q[:60]}")
    except Exception as e:
        print(f"BLOCKED ({type(e).__name__}): {e}")

try_sql("INSERT INTO projects (project_name, budget, dept_id, start_date) VALUES ('AI Platform', 50000, 1, '2023-06-01')")  # UNIQUE
try_sql("INSERT INTO projects (project_name, budget, dept_id, start_date) VALUES ('New Project', -1000, 1, '2023-06-01')") # CHECK
try_sql("INSERT INTO projects (project_name, budget, dept_id, start_date) VALUES ('New Project', 50000, 99, '2023-06-01')")# FK'''),
    DIVIDER,

    section(3, "ALTER TABLE",
        "Modify an existing table structure — add columns, rename, drop."),
    *example('''# ALTER TABLE in SQLite (limited — can add columns, rename table/column)
conn.execute("ALTER TABLE projects ADD COLUMN end_date TEXT")
conn.execute("ALTER TABLE projects ADD COLUMN owner_id INTEGER REFERENCES employees(emp_id)")
conn.commit()

# Update the new columns
conn.execute("UPDATE projects SET owner_id = 1, end_date = '2023-12-31' WHERE project_id = 1")
conn.execute("UPDATE projects SET owner_id = 3 WHERE project_id = 2")
conn.commit()

sql("SELECT * FROM projects")'''),
    DIVIDER,

    section(4, "Keys and relationships",
        "**Primary Key**: unique identifier — no duplicates, no NULLs.  \n"
        "**Foreign Key**: links to another table's primary key.  \n"
        "**Composite Key**: primary key using multiple columns."),
    *example('''# Create a junction/bridge table (many-to-many)
conn.execute("DROP TABLE IF EXISTS employee_projects")
conn.execute("""
CREATE TABLE employee_projects (
    emp_id     INTEGER NOT NULL REFERENCES employees(emp_id),
    project_id INTEGER NOT NULL REFERENCES projects(project_id),
    role       TEXT    NOT NULL DEFAULT 'member',
    joined_at  TEXT    NOT NULL,
    PRIMARY KEY (emp_id, project_id)   -- composite primary key
)
""")
conn.execute("INSERT INTO employee_projects VALUES (1, 1, 'lead', '2023-01-15')")
conn.execute("INSERT INTO employee_projects VALUES (2, 1, 'member', '2023-01-20')")
conn.execute("INSERT INTO employee_projects VALUES (3, 2, 'lead', '2023-03-01')")
conn.commit()
sql("""
SELECT e.first_name, p.project_name, ep.role
FROM employee_projects ep
JOIN employees e ON ep.emp_id = e.emp_id
JOIN projects  p ON ep.project_id = p.project_id
""")'''),

    tricks([
        "Always define primary keys — they automatically create an index.",
        "`INTEGER PRIMARY KEY` in SQLite = alias for rowid — very fast lookups.",
        "Use `NOT NULL` by default and only allow NULLs when you genuinely need to represent 'unknown'.",
        "Foreign keys must be enabled in SQLite: `PRAGMA foreign_keys = ON;` (off by default).",
        "Composite primary keys (emp_id, project_id) prevent duplicate enrollments without extra logic.",
    ]),

    facts([
        "Edgar Codd's 12 rules for relational databases (1970) laid the foundation for SQL.",
        "BCNF (Boyce-Codd Normal Form) is slightly stronger than 3NF — handles edge cases in compound keys.",
        "Most production databases are kept at 3NF for OLTP; data warehouses often denormalize (star schema).",
        "SQLite enables foreign key enforcement only after `PRAGMA foreign_keys = ON` — it's off by default for legacy compatibility.",
    ]),

    pitfalls([
        "SQLite foreign key enforcement is disabled by default — run `PRAGMA foreign_keys = ON` each connection.",
        "Adding NOT NULL to an existing column fails if the column has NULLs — provide a DEFAULT first.",
        "Over-normalization: splitting tables too far creates excessive joins — balance with query needs.",
        "Autoincrement gaps: deleted rows leave gaps in IDs — never rely on sequential IDs for business logic.",
    ]),

    *practice(
        warmup=[
            "Create a `skills` table with: skill_id (PK), skill_name (unique, not null), category.",
            "Insert 5 skills into the table.",
        ],
        core=[
            "Create an `employee_skills` junction table linking employees to skills with a proficiency level.",
            "Add a `CHECK` constraint so proficiency must be between 1 and 5.",
            "Alter the skills table to add a `created_at` column with a default of 'now'.",
            "List all constraints on the projects table by querying sqlite_master.",
        ],
        challenge=[
            "Design a `meetings` table: multiple employees can attend, each meeting has a room and time. Write the CREATE TABLE statements.",
            "Show all 3NF violations you can find in a hypothetical single 'order_data' flat table with: order_id, customer_name, customer_email, product_name, product_category, quantity, price.",
        ],
    ),
    solutions("""
# Skills table
conn.execute('''
    CREATE TABLE IF NOT EXISTS skills (
        skill_id   INTEGER PRIMARY KEY AUTOINCREMENT,
        skill_name TEXT NOT NULL UNIQUE,
        category   TEXT NOT NULL
    )
''')
conn.commit()

# Insert skills
for s in [('Python','Programming'),('SQL','Data'),('Excel','Analytics'),
           ('Machine Learning','AI'),('Communication','Soft Skills')]:
    try:
        conn.execute("INSERT INTO skills (skill_name, category) VALUES (?,?)", s)
conn.commit()
sql("SELECT * FROM skills")

# Junction table
conn.execute('''
    CREATE TABLE IF NOT EXISTS employee_skills (
        emp_id      INTEGER NOT NULL REFERENCES employees(emp_id),
        skill_id    INTEGER NOT NULL REFERENCES skills(skill_id),
        proficiency INTEGER NOT NULL CHECK(proficiency BETWEEN 1 AND 5),
        PRIMARY KEY (emp_id, skill_id)
    )
''')
conn.commit()
"""),

    quiz([
        ("What is 1NF?", "First Normal Form: all column values must be atomic (indivisible), no repeating groups or arrays. Each cell holds exactly one value."),
        ("1NF vs 2NF?", "2NF builds on 1NF: every non-key attribute must depend on the WHOLE primary key. Eliminates partial dependencies (relevant for composite keys)."),
        ("Primary key vs unique key?", "Both enforce uniqueness. A table can have only one primary key (no NULLs allowed). A table can have multiple UNIQUE constraints (NULLs allowed by default)."),
        ("Why enable PRAGMA foreign_keys = ON?", "SQLite disables FK enforcement by default for performance and backward compatibility. Without it, you can insert invalid foreign key values — run PRAGMA foreign_keys = ON at connection start to enforce it."),
    ]),

    recap([
        "1NF: atomic values. 2NF: no partial dependencies. 3NF: no transitive dependencies.",
        "Constraints: NOT NULL, UNIQUE, PRIMARY KEY, FOREIGN KEY, CHECK, DEFAULT.",
        "ALTER TABLE: add columns, rename. SQLite limited — can't drop columns in older versions.",
        "Junction tables: implement many-to-many with composite primary keys.",
    ]),

    next_lesson("12", "Indexes"),
])


# =============================================================================
# 12 — Indexes
# =============================================================================
build_notebook("12_Indexes.ipynb", [
    banner("12", "Indexes",
           "Speed up queries with B-tree indexes — understand when they help and when they hurt.",
           learn=[
               "How B-tree indexes work",
               "CREATE INDEX and CREATE UNIQUE INDEX",
               "Composite indexes and column order",
               "Covering indexes",
               "EXPLAIN QUERY PLAN — read execution plans",
               "When indexes hurt performance",
           ],
           prereq=["Database Design"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "How indexes work",
        "A B-tree index is like a book's index — sorted entries pointing to row locations.  \n\n"
        "**Without index**: full table scan — reads every row O(n).  \n"
        "**With index**: B-tree lookup — O(log n), then read matching rows.  \n"
        "**Trade-off**: faster reads, slower writes, extra disk space."),
    *example('''# Check existing indexes (primary keys create them automatically)
sql("SELECT name, tbl_name, sql FROM sqlite_master WHERE type='index' ORDER BY tbl_name")'''),
    DIVIDER,

    section(2, "CREATE INDEX",
        "Create indexes on columns used in WHERE, JOIN, and ORDER BY clauses."),
    *example('''# Execution plan WITHOUT index
print("=== Before index — query plan ===")
sql("EXPLAIN QUERY PLAN SELECT * FROM employees WHERE salary > 80000")
print()

# Create index on salary
conn.execute("CREATE INDEX IF NOT EXISTS idx_emp_salary ON employees(salary)")
conn.commit()
print("Index created: idx_emp_salary ON employees(salary)")
print()

# Execution plan WITH index
print("=== After index — query plan ===")
sql("EXPLAIN QUERY PLAN SELECT * FROM employees WHERE salary > 80000")'''),
    *example('''# Create more useful indexes
conn.execute("CREATE INDEX IF NOT EXISTS idx_emp_dept   ON employees(dept_id)")
conn.execute("CREATE INDEX IF NOT EXISTS idx_ord_cust   ON orders(customer_id)")
conn.execute("CREATE INDEX IF NOT EXISTS idx_ord_prod   ON orders(product_id)")
conn.execute("CREATE INDEX IF NOT EXISTS idx_ord_date   ON orders(order_date)")
conn.commit()

# Show all indexes now
sql("SELECT name, tbl_name FROM sqlite_master WHERE type='index' ORDER BY tbl_name, name")'''),
    DIVIDER,

    section(3, "Composite indexes",
        "An index on multiple columns. Column order matters!  \n"
        "Index `(a, b)` helps queries on `a` or `(a, b)` — NOT on `b` alone."),
    *example('''# Composite index for common query pattern
conn.execute("CREATE INDEX IF NOT EXISTS idx_emp_dept_salary ON employees(dept_id, salary)")
conn.commit()

# This query can use the composite index
print("Query using composite index (dept_id + salary):")
sql("EXPLAIN QUERY PLAN SELECT first_name, salary FROM employees WHERE dept_id = 1 AND salary > 80000")
print()

# But this query can NOT use it efficiently (leading column missing)
print("Query without leading column:")
sql("EXPLAIN QUERY PLAN SELECT first_name, salary FROM employees WHERE salary > 80000")'''),
    DIVIDER,

    section(4, "Covering indexes",
        "A covering index contains ALL columns the query needs — avoids reading the table rows."),
    *example('''# Covering index: (dept_id, salary, first_name)
conn.execute("CREATE INDEX IF NOT EXISTS idx_covering ON employees(dept_id, salary, first_name)")
conn.commit()

sql("""
EXPLAIN QUERY PLAN
SELECT first_name, salary
FROM employees
WHERE dept_id = 1
ORDER BY salary DESC
""")'''),
    *example('''# Unique index — enforces uniqueness + index benefits
conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_emp_email ON customers(email)")
conn.commit()
print("Unique index created on customers(email)")

# Duplicate email will be blocked:
try:
    conn.execute("INSERT INTO customers VALUES (99,'Test','john@example.com','NYC','USA','2024-01-01')")
except Exception as e:
    print(f"Blocked: {e}")'''),

    tricks([
        "Index columns used in WHERE, JOIN ON, and ORDER BY — these are the query hotspots.",
        "`EXPLAIN QUERY PLAN` shows 'SCAN TABLE' (no index) vs 'SEARCH TABLE USING INDEX'.",
        "Foreign key columns should always be indexed — JOINs use them constantly.",
        "Low-cardinality columns (status with 3 values) rarely benefit from indexes.",
        "Composite index prefix rule: index (a,b,c) helps queries on a, (a,b), or (a,b,c).",
    ]),

    facts([
        "B-tree (Balanced tree) indexes have O(log n) lookup — a table of 1 million rows needs ~20 comparisons.",
        "PostgreSQL supports hash, GiST, GIN, and BRIN indexes in addition to B-tree.",
        "An index on a 10GB table might be 500MB — much smaller, fits in memory.",
        "SQL Server calls covering indexes 'non-clustered indexes with included columns'.",
    ]),

    pitfalls([
        "Too many indexes: each INSERT/UPDATE/DELETE must update all indexes — can slow writes 2-5x.",
        "Functions on indexed columns prevent index use: `WHERE UPPER(name) = 'ALICE'` — index on name is ignored.",
        "Indexes don't help `LIKE '%suffix'` — only `LIKE 'prefix%'` can use a B-tree index.",
        "Never index every column 'just in case' — analyze actual query patterns first.",
    ]),

    *practice(
        warmup=[
            "Run EXPLAIN QUERY PLAN on a simple SELECT * FROM employees WHERE dept_id = 1.",
            "Create an index on products(category).",
        ],
        core=[
            "Create a composite index on orders(customer_id, order_date) and verify with EXPLAIN.",
            "Create a covering index that speeds up: SELECT first_name, salary FROM employees WHERE dept_id = 3.",
            "Show all indexes in the database using sqlite_master.",
            "Drop the idx_covering index and verify it's gone.",
        ],
        challenge=[
            "Design the optimal index strategy for a query joining orders, customers, and products filtering by customer country and order date range.",
            "Explain why an index on employees(salary) would NOT help the query: SELECT * FROM employees WHERE ROUND(salary, -3) = 90000.",
        ],
    ),
    solutions("""
# Create index on products(category)
conn.execute("CREATE INDEX IF NOT EXISTS idx_prod_cat ON products(category)")
conn.commit()
sql("EXPLAIN QUERY PLAN SELECT * FROM products WHERE category = 'Electronics'")

# Composite index on orders
conn.execute("CREATE INDEX IF NOT EXISTS idx_ord_cust_date ON orders(customer_id, order_date)")
conn.commit()
sql("EXPLAIN QUERY PLAN SELECT * FROM orders WHERE customer_id = 1 AND order_date >= '2023-03-01'")

# Drop an index
conn.execute("DROP INDEX IF EXISTS idx_covering")
conn.commit()
sql("SELECT name FROM sqlite_master WHERE type='index' ORDER BY name")
"""),

    quiz([
        ("B-tree index — what is the time complexity?", "O(log n) lookup. A balanced binary search tree. For 1 million rows: ~20 comparisons. Full scan = O(n)."),
        ("When does an index NOT help?", "1) Functions on the indexed column: WHERE UPPER(col)=... 2) LIKE '%suffix'. 3) Low-cardinality columns (few distinct values). 4) Very small tables (scan is faster than index lookup overhead)."),
        ("Composite index (a, b, c) — which queries does it help?", "Queries filtering on a alone, (a,b), or (a,b,c). NOT queries on b alone or c alone — the leading column must be present."),
        ("What is EXPLAIN QUERY PLAN?", "Shows how SQLite plans to execute a query: table scan vs index scan, which index is used, join order. 'SCAN TABLE' = full scan (slow); 'SEARCH TABLE USING INDEX' = index used (fast)."),
    ]),

    recap([
        "Indexes = B-tree sorted pointers — O(log n) lookup vs O(n) full scan.",
        "Create indexes on: WHERE columns, JOIN columns (FK), ORDER BY columns.",
        "Composite index: column order matters — leading column must match the query.",
        "EXPLAIN QUERY PLAN: verify index usage. 'SCAN TABLE' = no index.",
    ]),

    next_lesson("13", "Transactions"),
])


# =============================================================================
# 13 — Transactions
# =============================================================================
build_notebook("13_Transactions.ipynb", [
    banner("13", "Transactions",
           "ACID guarantees, BEGIN/COMMIT/ROLLBACK, and SAVEPOINT for safe data changes.",
           learn=[
               "ACID properties — Atomicity, Consistency, Isolation, Durability",
               "BEGIN, COMMIT, ROLLBACK",
               "SAVEPOINT, RELEASE, ROLLBACK TO SAVEPOINT",
               "Autocommit mode vs explicit transactions",
               "Isolation levels and concurrency",
               "Practical transaction patterns",
           ],
           prereq=["Indexes"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "ACID properties",
        "| Property | Meaning | Example |\n"
        "|----------|---------|--------|\n"
        "| **Atomicity** | All or nothing — partial updates never committed | Bank transfer: both debit and credit succeed, or neither does |\n"
        "| **Consistency** | DB moves from one valid state to another | Constraint violations roll back entire transaction |\n"
        "| **Isolation** | Concurrent transactions don't interfere | Two simultaneous sales don't oversell stock |\n"
        "| **Durability** | Committed data survives crashes | Written to disk — not lost on power failure |"),
    *example('''# Demonstrate atomicity — bad transfer without transaction
print("Before transfer:")
sql("SELECT emp_id, first_name, salary FROM employees WHERE emp_id IN (1,2)")
print()

# Simulate a salary adjustment (should be atomic)
try:
    conn.execute("BEGIN")
    conn.execute("UPDATE employees SET salary = salary - 5000 WHERE emp_id = 1")  # Alice
    conn.execute("UPDATE employees SET salary = salary + 5000 WHERE emp_id = 2")  # Bob
    conn.commit()
    print("Transfer committed successfully")
except Exception as e:
    conn.rollback()
    print(f"Rolled back: {e}")

print()
print("After transfer:")
sql("SELECT emp_id, first_name, salary FROM employees WHERE emp_id IN (1,2)")'''),
    DIVIDER,

    section(2, "BEGIN, COMMIT, ROLLBACK",
        "Explicit transaction control — wrap multiple statements to make them atomic."),
    *example('''# ROLLBACK — undo uncommitted changes
print("Before rollback test:")
sql("SELECT COUNT(*) AS order_count FROM orders")
print()

conn.execute("BEGIN")
conn.execute("DELETE FROM orders WHERE status = 'pending'")
print("Mid-transaction (pending orders deleted):")
sql("SELECT COUNT(*) AS order_count FROM orders")  # reflects DELETE

conn.rollback()  # undo!
print()
print("After ROLLBACK (restored):")
sql("SELECT COUNT(*) AS order_count FROM orders")'''),
    DIVIDER,

    section(3, "SAVEPOINT — partial rollback",
        "SAVEPOINTs allow rolling back to a specific point within a transaction."),
    *example('''# SAVEPOINT demo
conn.execute("BEGIN")

# Step 1: safe insert
conn.execute("INSERT INTO departments VALUES (6,'Legal','New York',250000)")
conn.execute("SAVEPOINT after_dept")  # save progress here

# Step 2: risky insert
conn.execute("INSERT INTO departments VALUES (7,'Operations','Chicago',350000)")
print("After both inserts:")
sql("SELECT * FROM departments WHERE dept_id IN (6,7)")

# Step 3: rollback ONLY step 2
conn.execute("ROLLBACK TO SAVEPOINT after_dept")
print()
print("After rollback to savepoint:")
sql("SELECT * FROM departments WHERE dept_id IN (6,7)")

# Step 4: commit step 1
conn.execute("RELEASE SAVEPOINT after_dept")
conn.commit()
print()
print("Committed (only dept 6):")
sql("SELECT * FROM departments WHERE dept_id >= 6")'''),
    DIVIDER,

    section(4, "Autocommit and isolation",
        "By default, SQLite is in **autocommit** mode — each statement is its own transaction.  \n"
        "Explicit `BEGIN` starts a deferred transaction."),
    *example('''# Autocommit vs explicit transaction
import sqlite3

# Two connections — demonstrate isolation
conn1 = sqlite3.connect(":memory:")
conn2 = sqlite3.connect(":memory:")

# Setup in conn1
conn1.executescript("""
CREATE TABLE balance (id INTEGER PRIMARY KEY, amount REAL);
INSERT INTO balance VALUES (1, 1000.0);
""")

# conn1 begins a transaction
conn1.execute("BEGIN")
conn1.execute("UPDATE balance SET amount = 500 WHERE id = 1")

# conn2 cannot see conn1's uncommitted change (in a shared DB)
# In memory DBs are separate, but this illustrates the concept:
print("Isolation: other connections see committed state until COMMIT")
print("Read uncommitted / repeatable read / serializable = isolation levels")
print()
print("SQLite supports: DEFERRED, IMMEDIATE, EXCLUSIVE transactions")
conn1.rollback()'''),

    tricks([
        "Always use `try/except` with transactions: `except: conn.rollback(); raise`.",
        "SQLite autocommit is ON by default — start explicit transactions for multi-statement changes.",
        "SAVEPOINT is nestable — `SAVEPOINT sp1` inside `SAVEPOINT sp2` is valid.",
        "`conn.execute('BEGIN IMMEDIATE')` — prevents other writers while allowing readers.",
        "Keep transactions short — long transactions hold locks and block other connections.",
    ]),

    facts([
        "ACID was defined by Härder and Reuter in 1983 — foundational to every relational database.",
        "SQLite uses WAL (Write-Ahead Logging) mode for concurrent reads during writes.",
        "PostgreSQL uses MVCC (Multi-Version Concurrency Control) — readers never block writers.",
        "Bank transfers are the canonical ACID example — the money must not vanish between debit and credit.",
    ]),

    pitfalls([
        "Forgetting `conn.commit()` after DML (INSERT/UPDATE/DELETE) — changes are lost when connection closes.",
        "Long-running transactions hold locks — can cause deadlocks and timeouts in concurrent systems.",
        "ROLLBACK only undoes uncommitted changes — once committed, data is permanent.",
        "In Python's sqlite3, the connection is in autocommit for DDL (CREATE/DROP) but not for DML — behavior is nuanced.",
    ]),

    *practice(
        warmup=[
            "Write a transaction that inserts a new department and immediately rolls it back.",
            "Show the current auto-commit mode behavior in Python's sqlite3.",
        ],
        core=[
            "Write a transaction that transfers $10,000 salary from employee 1 to employee 3 atomically.",
            "Use SAVEPOINT to insert two orders — keep the first, rollback the second.",
            "Simulate a failed transaction (constraint violation) and show the rollback restores the state.",
            "Count rows in orders before and after an uncommitted DELETE (then rollback).",
        ],
        challenge=[
            "Write a reusable Python function `transfer_salary(from_id, to_id, amount)` using a transaction.",
            "Implement a multi-step employee onboarding: insert employee, assign to department, add to a project — all or nothing.",
        ],
    ),
    solutions("""
# Salary transfer function
def transfer_salary(from_id, to_id, amount, conn=conn):
    try:
        conn.execute('BEGIN')
        conn.execute('UPDATE employees SET salary = salary - ? WHERE emp_id = ?', (amount, from_id))
        conn.execute('UPDATE employees SET salary = salary + ? WHERE emp_id = ?', (amount, to_id))
        conn.commit()
        print(f'Transferred {amount} from emp {from_id} to emp {to_id}')
    except Exception as e:
        conn.rollback()
        print(f'Rolled back: {e}')

# Before
sql("SELECT emp_id, first_name, salary FROM employees WHERE emp_id IN (1,3)")
transfer_salary(1, 3, 5000)
sql("SELECT emp_id, first_name, salary FROM employees WHERE emp_id IN (1,3)")
"""),

    quiz([
        ("What does 'Atomicity' mean in ACID?", "All operations in a transaction succeed together, or none of them do. There is no partial state — if any step fails, all steps are rolled back."),
        ("COMMIT vs ROLLBACK?", "COMMIT permanently saves all changes made in the current transaction. ROLLBACK undoes all changes back to the start of the transaction (or to a SAVEPOINT)."),
        ("What is a SAVEPOINT?", "A named point within a transaction you can roll back to without undoing the entire transaction. SAVEPOINT name; ... ROLLBACK TO name; keeps earlier changes intact."),
        ("Autocommit in Python sqlite3?", "Python's sqlite3 module starts implicit transactions for DML (INSERT/UPDATE/DELETE/REPLACE) but NOT for DDL (CREATE/DROP). Calling conn.commit() commits; conn.close() without commit loses changes."),
    ]),

    recap([
        "ACID: Atomicity (all-or-nothing), Consistency (valid state), Isolation (no interference), Durability (persists).",
        "BEGIN/COMMIT/ROLLBACK: explicit transaction control for multi-step operations.",
        "SAVEPOINT: partial rollback within a transaction — nest for complex workflows.",
        "Always commit or rollback — unclosed transactions waste locks and risk data loss.",
    ]),

    next_lesson("14", "Advanced Aggregations"),
])


# =============================================================================
# 14 — Advanced Aggregations
# =============================================================================
build_notebook("14_Advanced_Aggregations.ipynb", [
    banner("14", "Advanced Aggregations",
           "Conditional aggregation, FILTER, percentile simulation, and pivot with CASE WHEN.",
           learn=[
               "Conditional aggregation — SUM/COUNT with CASE WHEN",
               "FILTER clause (PostgreSQL standard)",
               "Computing percentiles with window functions",
               "Pivot tables using CASE WHEN",
               "Rollup-style totals with UNION ALL",
               "Weighted averages and custom metrics",
           ],
           prereq=["Transactions"]),
    DIVIDER,
    SETUP_CELL,
    DIVIDER,

    section(1, "Conditional aggregation — CASE inside aggregates",
        "Aggregate only rows that match a condition — the most portable approach."),
    *example('''# Order status summary: one row, four counts
sql("""
SELECT
    COUNT(*)                                              AS total,
    SUM(CASE WHEN status='completed' THEN 1 ELSE 0 END)  AS completed,
    SUM(CASE WHEN status='shipped'   THEN 1 ELSE 0 END)  AS shipped,
    SUM(CASE WHEN status='pending'   THEN 1 ELSE 0 END)  AS pending,
    ROUND(100.0 * SUM(CASE WHEN status='completed' THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_done
FROM orders
""")'''),
    *example('''# Revenue by category and order status — multi-dimensional
sql("""
SELECT
    p.category,
    ROUND(SUM(CASE WHEN o.status='completed' THEN o.quantity*p.price ELSE 0 END), 2) AS completed_rev,
    ROUND(SUM(CASE WHEN o.status='shipped'   THEN o.quantity*p.price ELSE 0 END), 2) AS shipped_rev,
    ROUND(SUM(CASE WHEN o.status='pending'   THEN o.quantity*p.price ELSE 0 END), 2) AS pending_rev,
    ROUND(SUM(o.quantity*p.price), 2)                                                  AS total_rev
FROM orders o
JOIN products p ON o.product_id = p.product_id
GROUP BY p.category
ORDER BY total_rev DESC
""")'''),
    DIVIDER,

    section(2, "Percentile simulation with window functions",
        "SQL has no PERCENTILE() function in SQLite. Simulate with NTILE or ROW_NUMBER."),
    *example('''# Salary percentiles using NTILE
sql("""
WITH salary_tiles AS (
    SELECT
        first_name, salary,
        NTILE(100) OVER (ORDER BY salary) AS percentile
    FROM employees
)
SELECT
    first_name, salary, percentile,
    CASE
        WHEN percentile >= 90 THEN 'Top 10%'
        WHEN percentile >= 75 THEN 'Top 25%'
        WHEN percentile >= 50 THEN 'Top 50%'
        ELSE 'Bottom 50%'
    END AS tier
FROM salary_tiles
ORDER BY salary DESC
""")'''),
    *example('''# Median salary (50th percentile)
sql("""
WITH ranked AS (
    SELECT salary,
           ROW_NUMBER() OVER (ORDER BY salary) AS rn,
           COUNT(*) OVER () AS total
    FROM employees
)
SELECT ROUND(AVG(salary), 0) AS median_salary
FROM ranked
WHERE rn IN (total/2, total/2 + 1, (total+1)/2)
""")'''),
    DIVIDER,

    section(3, "Pivot with CASE WHEN",
        "Turn row values into columns — the SQL pivot pattern."),
    *example('''# Pivot: dept headcount by salary band (rows = depts, cols = bands)
sql("""
SELECT
    d.dept_name,
    SUM(CASE WHEN e.salary < 60000  THEN 1 ELSE 0 END) AS junior,
    SUM(CASE WHEN e.salary BETWEEN 60000 AND 79999 THEN 1 ELSE 0 END) AS mid,
    SUM(CASE WHEN e.salary >= 80000  THEN 1 ELSE 0 END) AS senior,
    COUNT(*) AS total
FROM employees e
JOIN departments d ON e.dept_id = d.dept_id
GROUP BY d.dept_name
ORDER BY d.dept_name
""")'''),
    DIVIDER,

    section(4, "Rollup totals with UNION ALL",
        "Simulate GROUP BY ROLLUP (not supported in SQLite) with UNION ALL."),
    *example('''# Department salary totals + grand total row
sql("""
SELECT dept_id, ROUND(SUM(salary), 0) AS total_salary, COUNT(*) AS headcount
FROM employees
GROUP BY dept_id

UNION ALL

SELECT NULL AS dept_id, ROUND(SUM(salary), 0) AS total_salary, COUNT(*) AS headcount
FROM employees

ORDER BY dept_id
""")'''),
    *example('''# Weighted average salary across departments
sql("""
SELECT
    ROUND(SUM(salary * headcount) / SUM(headcount), 2) AS weighted_avg_salary
FROM (
    SELECT dept_id, AVG(salary) AS salary, COUNT(*) AS headcount
    FROM employees
    GROUP BY dept_id
)
""")'''),

    tricks([
        "`SUM(CASE WHEN cond THEN amount END)` — omit ELSE to use NULL instead of 0; NULL is ignored by SUM.",
        "`COUNT(CASE WHEN cond THEN 1 END)` = `SUM(CASE WHEN cond THEN 1 ELSE 0 END)` — both count condition matches.",
        "For exact median with even counts: `AVG(salary)` where `rn IN (n/2, n/2+1)` handles it.",
        "Pivot columns must be hardcoded in SQLite — no dynamic pivot. Use Python for dynamic pivots.",
        "ROLLUP(a, b) in PostgreSQL/SQL Server generates subtotals automatically — simulate with UNION ALL in SQLite.",
    ]),

    facts([
        "PIVOT keyword exists in SQL Server and Oracle but NOT in SQLite or PostgreSQL — always use CASE WHEN for portability.",
        "PostgreSQL supports `percentile_cont(0.5)` and `percentile_disc(0.5)` — exact percentile functions.",
        "Google BigQuery has APPROX_QUANTILES() for fast approximate percentiles on billion-row datasets.",
        "Conditional aggregation is often called 'horizontal aggregation' — turning row-level categories into column-level summaries.",
    ]),

    pitfalls([
        "SUM(CASE WHEN cond THEN 1 END) with no ELSE returns NULL for non-matching rows, then SUM ignores them — same result as ELSE 0 but subtly different if all rows don't match.",
        "Hard-coded pivot columns become stale when new categories appear — add a code review step.",
        "Median simulation assumes sorted consecutive integers in ROW_NUMBER() — gaps (from filters) can give wrong results.",
        "ROLLUP simulation with UNION ALL runs the table scan twice — use CTEs to materialise once.",
    ]),

    *practice(
        warmup=[
            "Count orders by each status using conditional aggregation in one row.",
            "Show revenue (quantity * price) split by product category.",
        ],
        core=[
            "Pivot: show monthly order counts with each month as a separate column (Jan, Feb, Mar, ...).",
            "Compute the 25th, 50th, and 75th percentile salaries.",
            "Show weighted average price per category (weight = stock).",
            "Add a grand total row to the department headcount query.",
        ],
        challenge=[
            "Compute a salary Gini coefficient approximation: mean absolute difference / (2 * mean * n*(n-1)/2).",
            "For each customer, show orders split by status with totals, in a single row per customer.",
        ],
    ),
    solutions("""
# One-row order status summary
sql('''
    SELECT
        SUM(CASE WHEN status='completed' THEN 1 ELSE 0 END) AS completed,
        SUM(CASE WHEN status='shipped'   THEN 1 ELSE 0 END) AS shipped,
        SUM(CASE WHEN status='pending'   THEN 1 ELSE 0 END) AS pending
    FROM orders
''')

# Salary percentiles
sql('''
    WITH t AS (
        SELECT salary, NTILE(4) OVER (ORDER BY salary) AS quartile
        FROM employees
    )
    SELECT quartile,
           MIN(salary) AS min_sal,
           MAX(salary) AS max_sal,
           ROUND(AVG(salary),0) AS avg_sal
    FROM t GROUP BY quartile ORDER BY quartile
''')

# Monthly pivot (Jan-Jun 2023)
sql('''
    SELECT
        SUM(CASE WHEN strftime('%m',order_date)='01' THEN 1 ELSE 0 END) AS jan,
        SUM(CASE WHEN strftime('%m',order_date)='02' THEN 1 ELSE 0 END) AS feb,
        SUM(CASE WHEN strftime('%m',order_date)='03' THEN 1 ELSE 0 END) AS mar,
        SUM(CASE WHEN strftime('%m',order_date)='04' THEN 1 ELSE 0 END) AS apr,
        SUM(CASE WHEN strftime('%m',order_date)='05' THEN 1 ELSE 0 END) AS may,
        SUM(CASE WHEN strftime('%m',order_date)='06' THEN 1 ELSE 0 END) AS jun
    FROM orders WHERE strftime('%Y',order_date)='2023'
''')
"""),

    quiz([
        ("How does conditional aggregation work?", "SUM(CASE WHEN condition THEN value ELSE 0 END) — includes value in the sum only when condition is true, zero otherwise. The outer SUM works on these per-row values."),
        ("Why is pivot hard in SQL?", "Column names must be known at query-write time — SQL can't dynamically create columns based on data values. New categories require query changes. Use application code for dynamic pivots."),
        ("How to approximate median in SQL without a percentile function?", "Use ROW_NUMBER() OVER (ORDER BY col) to get ranks and COUNT(*) for total. Select rows at n/2 and n/2+1 (for even count), then AVG those two values."),
        ("What is a weighted average?", "SUM(value * weight) / SUM(weight). Example: average price weighted by stock = SUM(price * stock) / SUM(stock). Simple average treats all items equally; weighted average accounts for volume."),
    ]),

    recap([
        "Conditional aggregation: `SUM(CASE WHEN cond THEN val ELSE 0 END)` — aggregate subsets inline.",
        "Pivot: one CASE WHEN per column — hardcoded category values become column headers.",
        "Percentile: NTILE(100) OVER (ORDER BY col) — or ROW_NUMBER for exact median.",
        "ROLLUP simulation: UNION ALL with a second query using NULL for the group key.",
    ]),

    next_lesson("15", "Set Operations"),
])

print(f"\nSQL Part 2 (lessons 08-14) built in {ROOT.resolve()}")
