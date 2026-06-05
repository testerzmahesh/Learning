"""Helpers for building consistent, beautifully formatted Jupyter notebooks.

Every notebook produced with `build_notebook` follows the same visual layout:

    1.  Title banner  (h1 + tagline + "What you'll learn" + prerequisites)
    2.  Numbered SECTIONS with a horizontal divider between each
            each section may contain:
                - explanation (markdown)
                - example code cell
                - "Try it" / output note
    3.  TRICKS & SHORTCUTS  block
    4.  FUN FACTS  block
    5.  COMMON PITFALLS  block (optional)
    6.  PRACTICE  block — three tiers:  Warm-up / Core / Challenge
    7.  Hidden SOLUTIONS  (collapsible <details>)
    8.  QUICK QUIZ  with toggled answers
    9.  RECAP  bullet list
    10. NEXT LESSON  pointer

The goal:  every notebook reads the same way, looks the same, and tells the
learner exactly where they are at any moment.  No clutter, no surprises.
"""
from __future__ import annotations
import json, pathlib
from typing import Iterable

ROOT = pathlib.Path(__file__).parent / "Python"
ROOT.mkdir(exist_ok=True)


# ---------- low-level cell builders ------------------------------------------------

def _md(text: str) -> dict:
    return {"cell_type": "markdown", "metadata": {},
            "source": text.splitlines(keepends=True)}

def _code(text: str) -> dict:
    return {"cell_type": "code", "execution_count": None, "metadata": {},
            "outputs": [], "source": text.splitlines(keepends=True)}


# ---------- high-level block builders ---------------------------------------------

DIVIDER = _md("---\n")


def banner(num: str, title: str, tagline: str,
           learn: list[str], prereq: list[str] | None = None) -> dict:
    """Top-of-notebook banner."""
    learn_md = "\n".join(f"- {x}" for x in learn)
    prereq_md = ""
    if prereq:
        prereq_md = "\n\n**Prerequisites:** " + ", ".join(f"`{p}`" for p in prereq)
    return _md(
        f"# {num} — {title}\n\n"
        f"> {tagline}\n\n"
        f"### 🎯 What you'll learn\n{learn_md}"
        f"{prereq_md}\n"
    )


def section(num: int, title: str, body: str) -> dict:
    """A numbered section header with explanation."""
    return _md(f"## {num}. {title}\n\n{body}\n")


def example(body: str, caption: str | None = None) -> list[dict]:
    """A labeled code example (optional caption above the cell)."""
    cells: list[dict] = []
    if caption:
        cells.append(_md(f"**Example — {caption}**\n"))
    cells.append(_code(body))
    return cells


def note(text: str) -> dict:
    """Highlighted note / info callout."""
    return _md(f"> ℹ️  **Note** — {text}\n")


def warn(text: str) -> dict:
    """Warning callout."""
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
    """Three-tier practice block + an empty code cell to work in."""
    def fmt(level, emoji, items):
        body = "\n".join(f"{i+1}. {x}" for i, x in enumerate(items))
        return f"### {emoji} {level}\n{body}\n"
    md_text = (
        "## 🛠️ Practice\n\n"
        "Work through these in order.  Don't peek at solutions until you've tried.\n\n"
        + fmt("Warm-up",   "🟢", warmup)   + "\n"
        + fmt("Core",      "🟡", core)     + "\n"
        + fmt("Challenge", "🔴", challenge)
    )
    return [_md(md_text), _code("# Your code below — try the warm-ups first.\n")]


def solutions(code_block: str) -> dict:
    """Collapsible solutions block (renders nicely in VS Code & Jupyter)."""
    return _md(
        "<details>\n"
        "<summary>✅ <b>Click to reveal solutions</b></summary>\n\n"
        f"```python\n{code_block.rstrip()}\n```\n\n"
        "</details>\n"
    )


def quiz(pairs: list[tuple[str, str]]) -> dict:
    """List of (question, answer) — answers are inside <details>."""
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
    return _md(f"---\n\n**Next →** [{num} — {title}]({num}_{title.replace(' ', '_')}.ipynb)\n")


# ---------- save -----------------------------------------------------------------

def build_notebook(filename: str, cells: list[dict]) -> None:
    """Wrap cells into a valid .ipynb file and write to ./Python/<filename>."""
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


# Re-export low-level builders too, for ad-hoc cells.
md = _md
code = _code
