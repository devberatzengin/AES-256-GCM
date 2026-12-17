"""v2 corpus: loading, document-level split and non-overlapping test windows.

Split (stratified by domain, by DOCUMENT, fixed seed): 70% train / 10% calibration / 20% test.
Out-of-domain documents (domain starting with "ood_") are never trained or tuned on; they form
their own split "ood". No window of one document can ever leak into another split.

sample_windows() cuts every document of a split into disjoint chunks of the requested length and
draws them WITHOUT replacement, so within one call (one experiment cell, or a whole experiment
when `exclude` is shared) no two samples overlap.
"""
from __future__ import annotations

import functools
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import alphabet as alph  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
CORPUS = os.path.join(DATA, "corpus", "corpus.jsonl")
SPLITS = os.path.join(DATA, "corpus", "splits.json")
SEED = 2026
FRACTIONS = {"train": 0.70, "calibration": 0.10, "test": 0.20}


@functools.lru_cache(maxsize=1)
def documents() -> tuple[dict, ...]:
    with open(CORPUS, encoding="utf-8") as f:
        return tuple(json.loads(line) for line in f if line.strip())


def make_splits(seed: int = SEED) -> dict:
    """Assign every document to a split, stratified by domain."""
    by_domain = {}
    for d in documents():
        by_domain.setdefault(d["domain"], []).append(d["doc_id"])
    rnd = random.Random(seed)
    splits = {"train": [], "calibration": [], "test": [], "ood": []}
    for domain, ids in sorted(by_domain.items()):
        ids = sorted(ids)
        if domain.startswith("ood_"):
            splits["ood"] += ids
            continue
        rnd.shuffle(ids)
        n = len(ids)
        n_test = max(1, round(n * FRACTIONS["test"]))
        n_cal = max(1, round(n * FRACTIONS["calibration"]))
        splits["test"] += ids[:n_test]
        splits["calibration"] += ids[n_test:n_test + n_cal]
        splits["train"] += ids[n_test + n_cal:]
    return splits


@functools.lru_cache(maxsize=1)
def splits() -> dict:
    if os.path.exists(SPLITS):
        with open(SPLITS, encoding="utf-8") as f:
            s = json.load(f)
        ids = {d["doc_id"] for d in documents()}
        if set(sum(s.values(), [])) == ids:
            return s
    s = make_splits()
    with open(SPLITS, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=1)
    return s


def docs(split: str) -> list[dict]:
    ids = set(splits()[split])
    return [d for d in documents() if d["doc_id"] in ids]


@functools.lru_cache(maxsize=16)
def cleaned(split: str, alphabet: str = "TR26") -> tuple[tuple[str, str, str], ...]:
    """(doc_id, domain, cleaned letters) for every document of the split."""
    a = alph.get(alphabet)
    return tuple((d["doc_id"], d["domain"], a.clean(d["text"])) for d in docs(split))


def text(split: str, alphabet: str = "TR26") -> str:
    return "".join(t for _, _, t in cleaned(split, alphabet))


def raw_text(split: str) -> str:
    return "\n".join(d["text"] for d in docs(split))


class WindowSampler:
    """Draws disjoint windows from a split. Windows already handed out (in any length) are never
    reused while the sampler lives: share one sampler across the cells of an experiment."""

    def __init__(self, split: str, alphabet: str = "TR26", seed: int = SEED):
        self.docs = cleaned(split, alphabet)
        self.rnd = random.Random(seed)
        self.used = {doc_id: [] for doc_id, _, _ in self.docs}  # list of (start, end)

    def _free(self, doc_id, start, end):
        return all(end <= s or start >= e for s, e in self.used[doc_id])

    def sample(self, length: int, n: int, domains: tuple[str, ...] | None = None) -> list[dict]:
        cands = []
        for doc_id, domain, t in self.docs:
            if domains and domain not in domains:
                continue
            for start in range(0, len(t) - length + 1, length):
                if self._free(doc_id, start, start + length):
                    cands.append((doc_id, domain, start))
        if len(cands) < n:
            raise ValueError(f"only {len(cands)} disjoint windows of {length} letters left (asked {n})")
        self.rnd.shuffle(cands)
        # spread over documents: round-robin by document first
        by_doc = {}
        for c in cands:
            by_doc.setdefault(c[0], []).append(c)
        order, picked = list(by_doc), []
        self.rnd.shuffle(order)
        while len(picked) < n:
            for d in order:
                if by_doc[d] and len(picked) < n:
                    picked.append(by_doc[d].pop())
        texts = {doc_id: t for doc_id, _, t in self.docs}
        out = []
        for doc_id, domain, start in picked:
            self.used[doc_id].append((start, start + length))
            out.append({"doc_id": doc_id, "domain": domain, "start": start,
                        "text": texts[doc_id][start:start + length]})
        return out


def stats() -> list[dict]:
    """Documents / letters per split and domain (for the E0 table)."""
    rows = []
    s = splits()
    for split, ids in s.items():
        ids = set(ids)
        by = {}
        for d in documents():
            if d["doc_id"] in ids:
                r = by.setdefault(d["domain"], {"split": split, "domain": d["domain"], "documents": 0,
                                                "letters_tr29": 0, "letters_tr26": 0})
                r["documents"] += 1
                r["letters_tr29"] += len(alph.TR29.clean(d["text"]))
                r["letters_tr26"] += len(alph.TR26.clean(d["text"]))
        rows += sorted(by.values(), key=lambda r: r["domain"])
    return rows
