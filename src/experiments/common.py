"""Shared helpers for the v2 experiments: output paths, statistics, CSV/JSON IO, parallel map."""
from __future__ import annotations

import csv
import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if SRC not in sys.path:
    sys.path.insert(0, SRC)
ROOT = os.path.dirname(SRC)
OUT = os.environ.get("V2_OUTPUT") or os.path.join(ROOT, "output", "v2")  # reproduce.py --quick redirects it
SUCCESS = 0.90  # a sample is "solved" when at least 90% of its letters are correct
QUICK = os.environ.get("REPRO_QUICK") == "1"


def out(*parts) -> str:
    p = os.path.join(OUT, *parts)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def mcnemar(a: list[bool], b: list[bool]) -> dict:
    """Exact (binomial) McNemar test on paired outcomes. Returns discordant counts and p-value."""
    b01 = sum(1 for x, y in zip(a, b) if not x and y)
    b10 = sum(1 for x, y in zip(a, b) if x and not y)
    n = b01 + b10
    if n == 0:
        return {"b01": 0, "b10": 0, "p": 1.0}
    k = min(b01, b10)
    p = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return {"b01": b01, "b10": b10, "p": min(1.0, 2 * p)}


def write_csv(path: str, rows: list[dict]):
    if not rows:
        return
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)


def read_csv(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_json(path: str, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1, default=float)


def read_json(path: str):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def pmap(fn, items, workers: int | None = None, chunksize: int = 1):
    """Parallel map over processes (order preserved). workers=1 runs inline (debugging, CI)."""
    workers = workers or max(1, (os.cpu_count() or 2) - 2)
    if workers == 1 or len(items) <= 1:
        return [fn(i) for i in items]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        return list(ex.map(fn, items, chunksize=chunksize))


def summarise(rows, keys, ok="ok", acc="acc") -> list[dict]:
    """Group rows by `keys`; success rate with Wilson 95% CI and mean letter accuracy."""
    groups = {}
    for r in rows:
        groups.setdefault(tuple(r[k] for k in keys), []).append(r)
    outr = []
    for g, rs in groups.items():
        k = sum(bool(r[ok]) for r in rs)
        lo, hi = wilson(k, len(rs))
        d = dict(zip(keys, g))
        d.update(n=len(rs), success=round(k / len(rs), 4), ci_low=round(lo, 4), ci_high=round(hi, 4),
                 mean_acc=round(sum(float(r[acc]) for r in rs) / len(rs), 4))
        outr.append(d)
    return outr
