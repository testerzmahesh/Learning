"""Helpers for building Deep Learning learning notebooks.

Same visual contract as _nb_helpers.py (Python), _pd_helpers.py (Pandas),
_np_helpers.py (NumPy), _nlp_helpers.py (NLP), _ml_helpers.py (ML):
  banner → numbered sections → tricks → facts → pitfalls
  → three-tier practice → collapsible solutions → quiz → recap → next lesson
"""
from __future__ import annotations
import json, pathlib
from typing import Iterable

ROOT = pathlib.Path(__file__).parent / "Deep Learning"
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
        "Work through in order — try before peeking at solutions.\n\n"
        + fmt("Warm-up",   "🟢", warmup)   + "\n"
        + fmt("Core",      "🟡", core)     + "\n"
        + fmt("Challenge", "🔴", challenge)
    )
    return [_md(md_text), _code("# Your code here\n")]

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
    (ROOT / filename).write_text(json.dumps(nb, indent=1), encoding="utf-8")
    print("  ✓", filename)
