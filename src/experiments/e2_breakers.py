"""E2 - Breaker ablation: how strong is the statistical baseline before any LLM is involved?

Arms (scoring.PRESETS): legacy3 (original trigram on the original 15 KB corpus) / kn3 / kn4 / kn5 /
kn5+dict / kn5+dict+morph (strong baseline). The cipher type is given, so only breaking is measured.
Test windows are disjoint within every cipher variant (one WindowSampler per variant, all its lengths) and come from TEST documents only.

--tune : choose the dictionary / morphology weights (lam, mu) on CALIBRATION documents and write
         data/scorer.json (run before the main experiment).
Outputs: output/v2/e2/samples.csv, summary.csv, frontier.json (cells for the LLM experiment E3).
"""
from __future__ import annotations

import argparse
import itertools
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from experiments import common as C  # noqa: E402

import alphabet as alph  # noqa: E402
import ciphers  # noqa: E402
import scoring  # noqa: E402
import solver  # noqa: E402

# (cipher variant, lengths). "vigenere_long" = Vigenère with 10-14 letter keys.
CELLS = {
    "caesar": [15, 20, 30],
    "affine": [15, 20, 30],
    "vigenere": [30, 50, 80, 120],
    "vigenere_long": [80, 120, 200],
    "beaufort": [30, 50, 80, 120],
    "autokey": [30, 50, 80, 120],
    "substitution": [60, 80, 100, 150, 200],
    "transposition": [30, 50, 80],
    "playfair": [100, 200, 300, 400],
}
ARMS = list(scoring.PRESETS)
KEYLEN = {"vigenere_long": (10, 14)}


def base_type(v: str) -> str:
    return "vigenere" if v == "vigenere_long" else v


def make_tasks(split, alphabet, n, seed, cells=CELLS):
    a = alph.get(alphabet)
    from corpus import corpus as cp
    rnd = random.Random(seed)
    tasks = []
    for vi, (variant, lengths) in enumerate(cells.items()):
        t = base_type(variant)
        if not ciphers.supported(t, a.m):
            continue
        # one sampler per cipher variant: all samples of a variant (every length) are disjoint
        sampler = cp.WindowSampler(split, alphabet, seed=seed + 101 * vi)
        for L in lengths:
            for i, w in enumerate(sampler.sample(L, n)):
                x = a.to_numbers(w["text"], cleaned=True)
                key = ciphers.random_key(t, a.m, rnd, KEYLEN.get(variant, (3, 8)))
                c = ciphers.encrypt(x, t, key, a.m)
                truth = ciphers.canonical_plain(x, t, key, a.m)
                tasks.append({"variant": variant, "type": t, "length": L, "i": i, "doc_id": w["doc_id"],
                              "domain": w["domain"], "alphabet": alphabet, "cipher": a.to_text(c),
                              "truth": a.to_text(truth)})
    return tasks


def run_one(args):
    task, arm, lam, mu = args
    a = alph.get(task["alphabet"])
    lm, d, m = scoring.PRESETS[arm]
    sc = scoring.Scorer(a.name, lm, d, m, lam=lam, mu=mu, name=arm)
    c = a.to_numbers(task["cipher"], cleaned=True)
    truth = a.to_numbers(task["truth"], cleaned=True)
    t0 = time.time()
    s = solver.break_as(c, task["type"], sc)
    acc = solver.accuracy(s.plain, truth)
    return {**{k: task[k] for k in ("variant", "type", "length", "i", "doc_id", "domain", "alphabet")},
            "arm": arm, "acc": round(acc, 4), "ok": acc >= C.SUCCESS, "seconds": round(time.time() - t0, 2),
            "result": a.to_text(s.plain)}


def tune(alphabet: str, n: int, seed: int):
    cells = {"substitution": [80, 120], "vigenere": [40], "transposition": [40], "autokey": [40]}
    tasks = make_tasks("calibration", alphabet, n, seed, cells)
    grid = list(itertools.product([0.0, 0.3, 0.6, 1.0, 1.5], [0.0, 0.15, 0.3, 0.6]))
    jobs = [(t, "kn5+dict+morph", lam, mu) for t in tasks for lam, mu in grid]
    res = C.pmap(run_one, jobs, chunksize=4)
    scores = {}
    for (t, _, lam, mu), r in zip(jobs, res):
        scores.setdefault((lam, mu), []).append(r["acc"])
    rows = [{"alphabet": alphabet, "lam": lam, "mu": mu, "mean_acc": round(sum(v) / len(v), 4)} for (lam, mu), v in scores.items()]
    best = max(rows, key=lambda r: (r["mean_acc"], -r["lam"] - r["mu"]))
    path = scoring.WEIGHTS_FILE
    w = C.read_json(path) if os.path.exists(path) else {}
    w[alphabet] = {"lam": best["lam"], "mu": best["mu"], "calibration_mean_acc": best["mean_acc"]}
    C.write_json(path, w)
    C.write_csv(C.out("e2", f"tuning_{alphabet}.csv"), rows)
    print("tuned", alphabet, best)


def frontier(summary, arm=scoring.STRONG, lo=0.2, hi=0.8, max_cells=6):
    """Cells where the strong baseline solves 20-80%: room for the LLM to help. One or two per
    cipher variant, preferring rates nearest 50%."""
    cand = [s for s in summary if s["arm"] == arm and lo <= s["success"] <= hi and s["alphabet"] == "TR26"]
    cand.sort(key=lambda s: abs(s["success"] - 0.5))
    chosen, per = [], {}
    for s in cand:
        if per.get(s["variant"], 0) >= 2 or len(chosen) >= max_cells:
            continue
        per[s["variant"]] = per.get(s["variant"], 0) + 1
        chosen.append({"variant": s["variant"], "length": int(s["length"]), "baseline_success": s["success"]})
    return chosen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=50)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--alphabet", default="TR26")
    ap.add_argument("--arms", default=",".join(ARMS))
    ap.add_argument("--tune", action="store_true")
    ap.add_argument("--workers", type=int, default=None)
    ap.add_argument("--cells-json", default="", help='{"variant": [lengths], ...} instead of CELLS')
    ap.add_argument("--out-tag", default="", help="write to output/v2/e5/<tag>/ (used by E5)")
    ap.add_argument("--only", default="", help="re-run these variants of the full design (same samples and keys) "
                                               "and merge them into the existing samples.csv")
    args = ap.parse_args()
    if args.tune:
        tune(args.alphabet, max(5, args.n // 2), args.seed + 1)
        return
    arms = [x for x in args.arms.split(",") if x]
    if args.alphabet != "TR26":
        arms = [x for x in arms if x != "legacy3"]
    cells = json.loads(args.cells_json) if args.cells_json else CELLS
    tasks = make_tasks("test", args.alphabet, args.n, args.seed, cells)
    only = [v for v in args.only.split(",") if v]
    if only:
        tasks = [t for t in tasks if t["variant"] in only]
    jobs = [(t, arm, None, None) for t in tasks for arm in arms]
    # heaviest first for better load balance
    jobs.sort(key=lambda j: -(j[0]["length"] * (5 if j[0]["type"] in ("playfair", "substitution") else 1)))
    t0 = time.time()
    rows = C.pmap(run_one, jobs, workers=args.workers, chunksize=2)
    suffix = "" if args.alphabet == "TR26" else f"_{args.alphabet}"
    folder = ("e5", args.out_tag) if args.out_tag else ("e2",)
    if args.out_tag:
        suffix = ""
    if only:
        old = C.read_csv(C.out(*folder, f"samples{suffix}.csv"))
        for r in old:
            r["length"], r["i"], r["ok"] = int(r["length"]), int(r["i"]), r["ok"] == "True"
            r["acc"], r["seconds"] = float(r["acc"]), float(r["seconds"])
        rows = [r for r in old if r["variant"] not in only] + rows
    C.write_csv(C.out(*folder, f"samples{suffix}.csv"), rows)
    summ = C.summarise(rows, ["alphabet", "variant", "length", "arm"])
    summ.sort(key=lambda s: (s["variant"], s["length"], arms.index(s["arm"])))
    C.write_csv(C.out(*folder, f"summary{suffix}.csv"), summ)
    arms = list(dict.fromkeys([*arms, *(r["arm"] for r in rows)]))
    if args.alphabet == "TR26" and not args.out_tag and not args.cells_json:
        C.write_json(C.out("e2", "frontier.json"), frontier(summ))
    print(f"{len(rows)} runs in {time.time() - t0:.0f}s")
    for s in summ:
        print(f"{s['variant']:14s} {s['length']:4} {s['arm']:16s} {s['success']:.2f} acc {s['mean_acc']:.2f}")


if __name__ == "__main__":
    main()
