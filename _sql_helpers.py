"""Helpers for building SQL learning notebooks.

Same visual contract as all other series helpers:
  banner → numbered sections → tricks → facts → pitfalls
  → three-tier practice → collapsible solutions → quiz → recap → next lesson

All examples use Python's built-in sqlite3 — no external database required.
"""
from __future__ import annotations
import json, pathlib
from typing import Iterable

ROOT = pathlib.Path(__file__).parent / "SQL"
ROOT.mkdir(exist_ok=True)


def _md(text: str) -> dict:
    return {"cell_type": "markdown", "metadata": {},
            "source": text.splitlines(keepends=True)}

def _code(text: str) -> dict:
    return {"cell_type": "code", "execution_count": None, "metadata": {},
            "outputs": [], "source": text.splitlines(keepends=True)}


DIVIDER = _md("---\n")
md   = _md
code = _code


# ---------------------------------------------------------------------------
# Standard database setup cell — included in every notebook
# ---------------------------------------------------------------------------
DB_SETUP = '''import sqlite3

conn = sqlite3.connect(":memory:")

def sql(q, conn=conn):
    """Execute SQL and print a formatted table."""
    try:
        cur = conn.execute(q)
        if cur.description:
            cols  = [d[0] for d in cur.description]
            rows  = cur.fetchall()
            if not rows:
                print("  ".join(cols))
                print("(0 rows)")
                return
            widths = [
                max(len(cols[i]),
                    max(len(str(r[i]) if r[i] is not None else "NULL") for r in rows))
                for i in range(len(cols))
            ]
            bar = "+-" + "-+-".join("-" * w for w in widths) + "-+"
            print(bar)
            print("| " + " | ".join(f"{c:<{w}}" for c, w in zip(cols, widths)) + " |")
            print(bar)
            for row in rows:
                vals = [str(v) if v is not None else "NULL" for v in row]
                print("| " + " | ".join(f"{v:<{w}}" for v, w in zip(vals, widths)) + " |")
            print(bar)
            print(f"({len(rows)} row{'s' if len(rows) != 1 else ''})")
        else:
            conn.commit()
            print("Done.")
    except Exception as e:
        print(f"Error: {e}")

conn.executescript("""
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS employees;
DROP TABLE IF EXISTS departments;

CREATE TABLE departments (
    dept_id   INTEGER PRIMARY KEY,
    dept_name TEXT NOT NULL,
    location  TEXT,
    budget    REAL
);
INSERT INTO departments VALUES
(1,'Engineering','San Francisco',800000),(2,'Sales','New York',500000),
(3,'Marketing','Chicago',300000),(4,'HR','Boston',200000),
(5,'Finance','New York',400000);

CREATE TABLE employees (
    emp_id     INTEGER PRIMARY KEY,
    first_name TEXT,
    last_name  TEXT,
    dept_id    INTEGER,
    salary     REAL,
    hire_date  TEXT,
    manager_id INTEGER
);
INSERT INTO employees VALUES
(1,'Alice','Smith',1,95000,'2019-03-15',NULL),
(2,'Bob','Jones',1,85000,'2020-07-01',1),
(3,'Carol','White',2,72000,'2018-11-20',NULL),
(4,'Dave','Brown',2,68000,'2021-02-28',3),
(5,'Eve','Davis',3,61000,'2020-09-10',NULL),
(6,'Frank','Miller',3,58000,'2022-01-05',5),
(7,'Grace','Wilson',4,55000,'2019-06-15',NULL),
(8,'Henry','Moore',4,52000,'2021-08-22',7),
(9,'Iris','Taylor',5,78000,'2017-12-01',NULL),
(10,'Jack','Anderson',5,71000,'2020-03-30',9),
(11,'Karen','Thomas',1,91000,'2016-05-20',1),
(12,'Leo','Jackson',2,65000,'2022-09-01',3),
(13,'Mia','Harris',3,59000,'2023-01-15',5),
(14,'Nathan','Martin',1,88000,'2018-08-11',1),
(15,'Olivia','Garcia',5,74000,'2019-11-30',9);

CREATE TABLE products (
    product_id   INTEGER PRIMARY KEY,
    product_name TEXT,
    category     TEXT,
    price        REAL,
    stock        INTEGER
);
INSERT INTO products VALUES
(1,'Laptop Pro','Electronics',1299.99,50),
(2,'USB Hub','Electronics',29.99,200),
(3,'Monitor 27in','Electronics',399.99,75),
(4,'Keyboard','Electronics',79.99,150),
(5,'Python Book','Books',49.99,100),
(6,'SQL Guide','Books',39.99,80),
(7,'Desk Chair','Furniture',299.99,30),
(8,'Standing Desk','Furniture',599.99,20),
(9,'Coffee Mug','Office',12.99,500),
(10,'Notebook','Office',8.99,1000);

CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    name        TEXT,
    email       TEXT,
    city        TEXT,
    country     TEXT,
    join_date   TEXT
);
INSERT INTO customers VALUES
(1,'John Smith','john@example.com','New York','USA','2020-01-15'),
(2,'Jane Doe','jane@example.com','London','UK','2019-06-20'),
(3,'Bob Lee','bob@example.com','Toronto','Canada','2021-03-10'),
(4,'Alice Kim','alice@example.com','Seoul','Korea','2020-08-05'),
(5,'Carlos Ruiz','carlos@example.com','Madrid','Spain','2021-11-22'),
(6,'Emma White','emma@example.com','Sydney','Australia','2019-09-01'),
(7,'Liam Chen','liam@example.com','Shanghai','China','2022-02-14'),
(8,'Sophia Patel','sophia@example.com','Mumbai','India','2020-05-30'),
(9,'Noah Williams','noah@example.com','Chicago','USA','2021-07-18'),
(10,'Ava Martinez','ava@example.com','Miami','USA','2022-04-25');

CREATE TABLE orders (
    order_id    INTEGER PRIMARY KEY,
    customer_id INTEGER,
    product_id  INTEGER,
    quantity    INTEGER,
    order_date  TEXT,
    status      TEXT
);
INSERT INTO orders VALUES
(1,1,1,1,'2023-01-10','completed'),
(2,1,4,2,'2023-01-15','completed'),
(3,2,5,1,'2023-02-01','completed'),
(4,3,3,1,'2023-02-14','completed'),
(5,4,2,3,'2023-02-20','completed'),
(6,5,6,2,'2023-03-05','completed'),
(7,6,7,1,'2023-03-12','shipped'),
(8,7,1,2,'2023-03-20','shipped'),
(9,8,9,5,'2023-04-01','completed'),
(10,9,10,10,'2023-04-10','completed'),
(11,10,8,1,'2023-04-15','pending'),
(12,1,5,1,'2023-04-20','completed'),
(13,2,4,1,'2023-05-01','completed'),
(14,3,6,3,'2023-05-10','shipped'),
(15,4,1,1,'2023-05-15','completed'),
(16,5,3,2,'2023-05-20','pending'),
(17,6,2,4,'2023-06-01','completed'),
(18,7,9,3,'2023-06-05','completed'),
(19,8,10,5,'2023-06-10','completed'),
(20,9,7,1,'2023-06-15','shipped');
""")
print("Database ready!")
print("Tables: departments, employees, products, customers, orders")
'''

SETUP_CELL = _code(DB_SETUP)


# ---------------------------------------------------------------------------
# Standard cell builder functions (identical interface to all other helpers)
# ---------------------------------------------------------------------------

def banner(num: str, title: str, tagline: str,
           learn: list[str], prereq: list[str] | None = None) -> dict:
    learn_md = "\n".join(f"- {x}" for x in learn)
    pre = ""
    if prereq:
        pre = "\n\n**Prerequisites:** " + ", ".join(f"`{p}`" for p in prereq)
    return _md(
        f"# {num} — {title}\n\n"
        f"> {tagline}\n\n"
        f"### 🎯 What you'll learn\n{learn_md}"
        f"{pre}\n"
    )


def section(num, title: str, body: str) -> dict:
    return _md(f"## {num}. {title}\n\n{body}\n")


def example(body: str, caption: str | None = None) -> list[dict]:
    cells: list[dict] = []
    if caption:
        cells.append(_md(f"**Example — {caption}**\n"))
    cells.append(_code(body))
    return cells


def note(text: str) -> dict:
    return _md(f"> ℹ️  **Note** — {text}\n")

def warn(text: str) -> dict:
    return _md(f"> ⚠️  **Watch out** — {text}\n")

def tricks(items: Iterable[str]) -> dict:
    body = "\n".join(f"- {x}" for x in items)
    return _md(f"## ⚡ Tricks & Shortcuts\n\n{body}\n")

def facts(items: Iterable[str]) -> dict:
    body = "\n".join(f"- {x}" for x in items)
    return _md(f"## 🧠 Fun Facts\n\n{body}\n")

def pitfalls(items: Iterable[str]) -> dict:
    body = "\n".join(f"- {x}" for x in items)
    return _md(f"## 🚧 Common Pitfalls\n\n{body}\n")

def practice(warmup: list[str], core: list[str], challenge: list[str]) -> list[dict]:
    def fmt(level, emoji, items):
        body = "\n".join(f"{i+1}. {x}" for i, x in enumerate(items))
        return f"### {emoji} {level}\n{body}\n"
    md_text = (
        "## 🛠️ Practice\n\n"
        "Write the SQL queries — try before peeking at solutions.\n\n"
        + fmt("Warm-up",   "🟢", warmup)   + "\n"
        + fmt("Core",      "🟡", core)     + "\n"
        + fmt("Challenge", "🔴", challenge)
    )
    return [_md(md_text), _code("# Write your SQL here using sql('...')\n")]

def solutions(code_block: str) -> dict:
    return _md(
        "<details>\n"
        "<summary>✅ <b>Click to reveal solutions</b></summary>\n\n"
        f"```python\n{code_block.rstrip()}\n```\n\n"
        "</details>\n"
    )

def quiz(pairs: list[tuple[str, str]]) -> dict:
    items = []
    for q, a in pairs:
        items.append(
            f"{len(items)+1}. {q}  \n"
            f"   <details><summary>show answer</summary>{a}</details>"
        )
    body = "\n".join(items)
    return _md(f"## 🎯 Quick Quiz\n\n{body}\n")

def recap(points: list[str]) -> dict:
    body = "\n".join(f"- {x}" for x in points)
    return _md(f"## 📌 Recap\n\n{body}\n")

def next_lesson(num: str, title: str) -> dict:
    return _md(f"---\n\n**Next →** [{num} — {title}]({num}_{title.replace(' ','_')}.ipynb)\n")

def build_notebook(filename: str, cells: list[dict]) -> None:
    nb = {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "pygments_lexer": "ipython3"},
        },
        "nbformat": 4, "nbformat_minor": 5,
    }
    path = ROOT / filename
    path.write_text(json.dumps(nb, indent=1), encoding="utf-8")
    print(f"  ✓ {filename}")
