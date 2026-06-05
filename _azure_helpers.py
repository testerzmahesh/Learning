"""Helpers for building Azure Cloud learning notebooks.

Same interface as all other series helpers.
Uses in-memory mock clients (no real Azure account needed).
Swap MockCredential() for DefaultAzureCredential() to run against real Azure.
Install: pip install azure-identity azure-mgmt-resource azure-storage-blob azure-mgmt-storage
         azure-mgmt-compute azure-mgmt-network azure-mgmt-sql azure-cosmos azure-servicebus
         azure-mgmt-cosmosdb azure-mgmt-monitor azure-mgmt-keyvault azure-keyvault-secrets
         azure-ai-textanalytics azure-mgmt-containerservice azure-mgmt-web azure-mgmt-apimanagement
"""
from __future__ import annotations
import json, pathlib
from typing import Iterable

ROOT = pathlib.Path(__file__).parent / "Azure Cloud"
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
# Standard setup cell — included in EVERY Azure notebook
# ---------------------------------------------------------------------------
AZURE_SETUP = '''import os, json, builtins, datetime as dt, uuid, random
from unittest.mock import MagicMock

# ── constants ────────────────────────────────────────────────────────────────
SUBSCRIPTION_ID = "00000000-cafe-4azr-babe-learn00000001"
TENANT_ID       = "00000000-cafe-4azr-babe-learn00000002"
LOCATION        = "eastus"
RG              = "learning-rg"          # default resource group

os.environ.setdefault("AZURE_SUBSCRIPTION_ID", SUBSCRIPTION_ID)
os.environ.setdefault("AZURE_TENANT_ID",       TENANT_ID)
os.environ.setdefault("AZURE_CLIENT_ID",       "00000000-cafe-4azr-babe-learn00000003")
os.environ.setdefault("AZURE_CLIENT_SECRET",   "mock-secret-azure-learning")

# ── in-memory state store (shared across cells) ──────────────────────────────
if not hasattr(builtins, "_az"):
    builtins._az = {
        "resource_groups":   {},
        "storage_accounts":  {},
        "blobs":             {},   # key: "account/container/blob" -> bytes
        "vms":               {},
        "vnets":             {},
        "subnets":           {},
        "nsgs":              {},
        "public_ips":        {},
        "nics":              {},
        "sql_servers":       {},
        "sql_databases":     {},
        "function_apps":     {},
        "apim_services":     {},
        "cosmos_accounts":   {},
        "cosmos_dbs":        {},
        "cosmos_containers": {},
        "cosmos_items":      {},   # key: "account/db/ctr/id" -> dict
        "sb_namespaces":     {},
        "sb_queues":         {},
        "sb_topics":         {},
        "sb_messages":       {},   # key: "ns/queue" -> list[msg]
        "eg_topics":         {},
        "log_workspaces":    {},
        "metric_alerts":     {},
        "arm_deployments":   {},
        "aks_clusters":      {},
        "key_vaults":        {},
        "kv_secrets":        {},   # key: "vault/secret" -> value
        "kv_keys":           {},
        "ai_accounts":       {},
        "pipelines":         {},
        "eventhub_ns":       {},
        "eventhubs":         {},
    }
_az = builtins._az

# ── MockCredential — swap with DefaultAzureCredential() for real Azure ────────
class MockCredential:
    """Drop-in mock — no Azure account needed for all notebook examples."""
    def get_token(self, *scopes, **kwargs):
        t = MagicMock()
        t.token = "mock-bearer-token-for-azure-learning"
        t.expires_on = int(dt.datetime.now().timestamp()) + 3600
        return t

credential = MockCredential()
# In real Azure use: from azure.identity import DefaultAzureCredential
#                    credential = DefaultAzureCredential()

# ── Helpers ───────────────────────────────────────────────────────────────────
def pp(obj, _indent=2):
    """Pretty-print Azure SDK response objects."""
    if hasattr(obj, "as_dict"):
        print(json.dumps(obj.as_dict(), default=str, indent=_indent))
    elif hasattr(obj, "__dict__"):
        data = {k: v for k, v in obj.__dict__.items()
                if not k.startswith("_") and not callable(v)}
        print(json.dumps(data, default=str, indent=_indent))
    elif isinstance(obj, (dict, list)):
        print(json.dumps(obj, default=str, indent=_indent))
    else:
        print(obj)

def _res_id(rtype, name, rg=None):
    g = rg or RG
    return f"/subscriptions/{SUBSCRIPTION_ID}/resourceGroups/{g}/providers/{rtype}/{name}"

def _az_obj(**kwargs):
    """Create a mock Azure SDK response object."""
    obj = MagicMock()
    for k, v in kwargs.items():
        setattr(obj, k, v)
    obj.as_dict = lambda: kwargs
    return obj

print(f"Azure Learning Environment")
print(f"  Subscription: {SUBSCRIPTION_ID}")
print(f"  Tenant:       {TENANT_ID}")
print(f"  Location:     {LOCATION}  |  Resource Group: {RG}")
print(f"  Mode:         Mock (no Azure account needed)")
print(f"  Real Azure:   replace MockCredential() with DefaultAzureCredential()")
print(f"  Install:      pip install azure-identity azure-mgmt-resource azure-storage-blob")
'''

SETUP_CELL = _code(AZURE_SETUP)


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
        "Write the Azure SDK code — try before peeking at solutions.\n\n"
        + fmt("Warm-up",   "🟢", warmup)   + "\n"
        + fmt("Core",      "🟡", core)     + "\n"
        + fmt("Challenge", "🔴", challenge)
    )
    return [_md(md_text), _code("# Write your Azure SDK code here\n")]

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
