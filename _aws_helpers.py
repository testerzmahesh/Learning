"""Helpers for building AWS Cloud learning notebooks.

Same interface as all other series helpers.
Uses moto (https://github.com/getmoto/moto) to mock AWS APIs locally.
No real AWS account needed — every example runs in-process.
"""
from __future__ import annotations
import json, pathlib
from typing import Iterable

ROOT = pathlib.Path(__file__).parent / "AWS Cloud"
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
# Standard setup cell — included in EVERY AWS notebook
# ---------------------------------------------------------------------------
AWS_SETUP = '''import os, json, zipfile, io, boto3

# ── moto mock: intercepts all boto3 calls, no real AWS account needed ────────
try:
    from moto import mock_aws as _mock_aws
    import builtins as _bi
    if not getattr(_bi, "_moto_active", False):
        _mock = _mock_aws()
        _mock.start()
        _bi._moto_active = True
        _bi._moto_ctx    = _mock
    MOCK = True
    print("✓ moto mock active — all AWS calls run locally (no account needed)")
except ImportError:
    MOCK = False
    print("⚠  moto not found.")
    print("   Install:  pip install 'moto[all]' boto3")
    print("   Without moto, real AWS credentials are required.")

# Dummy credentials (boto3 requires them even in mock mode)
os.environ.setdefault("AWS_ACCESS_KEY_ID",     "AKIAIOSFODNN7TESTING")
os.environ.setdefault("AWS_SECRET_ACCESS_KEY", "wJalrXUtnFEMITESTINGKEY")
os.environ.setdefault("AWS_SECURITY_TOKEN",    "mock-token")
os.environ.setdefault("AWS_SESSION_TOKEN",     "mock-token")
os.environ.setdefault("AWS_DEFAULT_REGION",    "us-east-1")

REGION     = "us-east-1"
ACCOUNT_ID = boto3.client("sts", region_name=REGION).get_caller_identity()["Account"]

def pp(obj):
    """Pretty-print an AWS response — strips ResponseMetadata."""
    if isinstance(obj, dict):
        obj = {k: v for k, v in obj.items() if k != "ResponseMetadata"}
        if len(obj) == 1:
            obj = list(obj.values())[0]
    print(json.dumps(obj, indent=2, default=str))

def make_zip(filename, code_str):
    """Package a Python string into Lambda-ready zip bytes."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(filename, code_str)
    return buf.getvalue()

print(f"Region: {REGION}  |  Account: {ACCOUNT_ID}  |  boto3 {boto3.__version__}")
'''

SETUP_CELL = _code(AWS_SETUP)


# ---------------------------------------------------------------------------
# Standard cell builders — identical interface to all other series helpers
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
        "Write the boto3 code — try before peeking at solutions.\n\n"
        + fmt("Warm-up",   "🟢", warmup)   + "\n"
        + fmt("Core",      "🟡", core)     + "\n"
        + fmt("Challenge", "🔴", challenge)
    )
    return [_md(md_text), _code("# Write your boto3 code here\n")]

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
