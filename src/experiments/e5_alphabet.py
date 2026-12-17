"""E5 - 26-letter folded alphabet vs the real 29-letter Turkish alphabet.

(a) Information-theoretic table per alphabet (TEST documents):
      letter entropy H1, index of coincidence of natural text, entropy rate H_L (5-gram KN cross-
      entropy), redundancy D = log2|A| - H_L, and Shannon's unicity distance U = H(K) / D per cipher
      (key-space sizes from ciphers.key_space_bits: Vigenère 6-letter key, transposition 6 columns),
      plus the word-level vowel-harmony violation rate (folding hides ı/i, o/ö, u/ü contrasts).
(b) Breaker success in both alphabets on the same cells (E2 runner, arms kn5+dict and
    kn5+dict+morph, so the morphology gain is measured per alphabet).
(c) LLM repair success in both alphabets (E3 runner, condition marked_k3, local model + Flash).
Outputs: output/v2/e5/*.csv|png
"""
from __future__ import annotations

import argparse
import math
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from experiments import common as C  # noqa: E402
from experiments import plots  # noqa: E402

import alphabet as alph  # noqa: E402
import ciphers  # noqa: E402
import morphology  # noqa: E402
import ngram  # noqa: E402
from corpus import corpus as cp  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
BREAK_CELLS = {"vigenere": [30, 50], "autokey": [50], "beaufort": [50], "substitution": [100, 150, 200],
               "transposition": [30], "affine": [15]}
LLM_CELLS = "substitution:150,autokey:50"
UNICITY_TYPES = ["caesar", "affine", "vigenere", "autokey", "substitution", "transposition", "playfair"]


def info_table():
    rows = []
    for name in ("TR26", "TR29"):
        a = alph.get(name)
        seqs = [a.to_numbers(t, cleaned=True) for _, _, t in cp.cleaned("test", name)]
        x = np.concatenate(seqs)
        c = np.bincount(x, minlength=a.m).astype(float)
        p = c / c.sum()
        h1 = float(-(p[p > 0] * np.log2(p[p > 0])).sum())
        ioc = float((c * (c - 1)).sum() / (c.sum() * (c.sum() - 1)))
        hl = ngram.model(name, 5).cross_entropy_bits(seqs)
        D = math.log2(a.m) - hl
        viol = morphology.natural_violation_rate(cp.raw_text("test"), a)
        row = {"alphabet": name, "letters": a.m, "H0=log2|A|": round(math.log2(a.m), 4), "H1": round(h1, 4),
               "IoC": round(ioc, 5), "IoC_random=1/|A|": round(1 / a.m, 5), "H_L(5-gram)": round(hl, 4),
               "redundancy_D": round(D, 4), "redundancy_%": round(100 * D / math.log2(a.m), 2),
               "harmony_violation_rate": round(viol, 4)}
        for t in UNICITY_TYPES:
            if ciphers.supported(t, a.m):
                row[f"U_{t}"] = round(ciphers.key_space_bits(t, a.m) / D, 2)
        rows.append(row)
    return rows


def run(cmd):
    print("$", " ".join(cmd), flush=True)
    subprocess.run([sys.executable] + cmd, check=True, cwd=os.path.dirname(HERE))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--parts", default="info,break,llm")
    ap.add_argument("--n", type=int, default=50)
    ap.add_argument("--n-llm", type=int, default=30)
    ap.add_argument("--models", default="ollama:qwen2.5:3b,gemini:gemini-3.8-flash")
    args = ap.parse_args()
    parts = args.parts.split(",")
    if "info" in parts:
        rows = info_table()
        C.write_csv(C.out("e5", "information.csv"), rows)
        for r in rows:
            print(r)
        plots.assign(["TR26", "TR29"])
        types = [t for t in UNICITY_TYPES if f"U_{t}" in rows[0] and f"U_{t}" in rows[1]]
        plots.grouped_bars(C.out("e5", "unicity.png"), types,
                           {r["alphabet"]: [r[f"U_{t}"] for t in types] for r in rows},
                           "Shannon teklik uzaklığı U = H(K)/D (harf)", "harf", ylim=None, value_labels=True)
    if "break" in parts:
        import json
        cells = json.dumps(BREAK_CELLS)
        for a in ("TR26", "TR29"):
            run(["experiments/e2_breakers.py", "--alphabet", a, "--n", str(args.n), "--arms", "kn5+dict,kn5+dict+morph",
                 "--cells-json", cells, "--out-tag", f"e5_break_{a}"])
        rows = C.read_csv(C.out("e5", "e5_break_TR26", "summary.csv")) + C.read_csv(C.out("e5", "e5_break_TR29", "summary.csv"))
        C.write_csv(C.out("e5", "break_summary.csv"), rows)
        labels = [f"{v} {L}" for v, ls in BREAK_CELLS.items() for L in ls]
        series = {}
        for a in ("TR26", "TR29"):
            for arm in ("kn5+dict", "kn5+dict+morph"):
                series[f"{a} {arm}"] = [next((float(r["success"]) for r in rows if r["alphabet"] == a and r["arm"] == arm
                                              and r["variant"] == v and int(r["length"]) == L), float("nan"))
                                        for v, ls in BREAK_CELLS.items() for L in ls]
        plots.assign(list(series))
        plots.grouped_bars(C.out("e5", "break_success.png"), labels, series,
                           "Çözücü başarısı: 26 vs 29 harf, morfoloji etkisi", "başarı oranı")
    if "llm" in parts:
        for a in ("TR26", "TR29"):
            run(["experiments/e3_llm.py", "--alphabet", a, "--cells", LLM_CELLS, "--n", str(args.n_llm),
                 "--conditions", "marked_k3", "--models", args.models, "--tag", f"e5/llm_{a}"])
        rows = []
        for a in ("TR26", "TR29"):
            for r in C.read_csv(C.out("e5", f"llm_{a}", "summary.csv")):
                rows.append({"alphabet": a, **r})
        C.write_csv(C.out("e5", "llm_summary.csv"), rows)


if __name__ == "__main__":
    main()
