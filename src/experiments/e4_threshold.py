"""E4 - Calibrating the consistency threshold T on REAL LLM outputs (including hallucinations).

The original system never triggered its 0.60 threshold (lowest observed T = 0.83). Here the LLMs
are pushed into hallucinating on purpose: they receive starting decryptions produced with a
partly WRONG key (share q of the key wrong, q in 0 ... 0.9). On heavily corrupted starts small
local models typically invent fluent but unrelated Turkish text.

For every candidate repair:
   label "helps"  : applying its key fit raises letter accuracy (and does not lower it below the start)
   label "harms"  : it lowers accuracy (or invents text that the key cannot explain)
Threshold sweep 0.30 ... 0.95: ROC and precision-recall of "accept if T >= t", plus the table
"recovered texts vs damaged correct texts". The chosen threshold maximises recall subject to
precision >= 0.95 on the CALIBRATION documents and is then checked on TEST documents.
Outputs: output/v2/e4/*.csv|png, src/data/calibration_v2.json (threshold + language-score stats)
"""
from __future__ import annotations

import argparse
import os
import random
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from experiments import common as C  # noqa: E402
from experiments import plots  # noqa: E402

import alphabet as alph  # noqa: E402
import ciphers  # noqa: E402
import scoring  # noqa: E402
import solver  # noqa: E402
from corpus import corpus as cp  # noqa: E402
from llm import providers  # noqa: E402
from repair import keyfit, loop, prompts  # noqa: E402

TYPES = ["substitution", "vigenere", "beaufort", "autokey", "affine", "transposition"]
LEVELS = [0.0, 0.1, 0.3, 0.5, 0.7, 0.9]
THRESHOLDS = [round(t, 2) for t in np.arange(0.30, 0.96, 0.05)]


def corrupt_key(ctype, key, q, m, rnd):
    """Same cipher, a share q of the key wrong (start of a 'partly broken' decryption)."""
    if ctype == "substitution":
        key = np.array(key)
        idx = [i for i in range(m) if rnd.random() < q]
        vals = key[idx].copy()
        rnd.shuffle(vals)
        key[idx] = vals
        return key
    if ctype in ciphers.POLY:
        key = np.array(key)
        for i in range(len(key)):
            if rnd.random() < q:
                key[i] = rnd.randrange(m)
        return key
    if ctype == "affine":
        return (rnd.choice(ciphers.affine_multipliers(m)), rnd.randrange(m)) if rnd.random() < q else key
    if ctype == "transposition":
        key = list(key)
        for _ in range(int(round(q * len(key)))):
            i, j = rnd.randrange(len(key)), rnd.randrange(len(key))
            key[i], key[j] = key[j], key[i]
        return key
    return key


def make_items(split, alphabet, n_per, seed):
    a = alph.get(alphabet)
    rnd = random.Random(seed)
    items = []
    for ti, t in enumerate(TYPES):
        smp = cp.WindowSampler(split, alphabet, seed=seed + ti)
        for q in LEVELS:
            for w in smp.sample(rnd.choice([80, 100, 120, 150]), n_per):
                x = a.to_numbers(w["text"], cleaned=True)
                key = ciphers.random_key(t, a.m, rnd)
                c = ciphers.encrypt(x, t, key, a.m)
                start = ciphers.decrypt(c, t, corrupt_key(t, key, q, a.m, rnd), a.m)
                items.append({"type": t, "q": q, "doc_id": w["doc_id"], "cipher": c, "truth": x, "start": start})
    return items


def evaluate(item, model, sc, experiment):
    a = sc.a
    prompt = prompts.build(item["start"], a, "plain", 3)
    r = providers.complete(prompt, model, timeout=90, experiment=experiment,
                           meta={"type": item["type"], "q": item["q"], "doc": item["doc_id"]})
    rows = []
    if r.status != "ok":
        return [{"model": model, "type": item["type"], "q": item["q"], "status": r.status}]
    cands = prompts.parse_candidates(r.text, len(item["start"]), a, 3, a.to_text(item["start"]))
    acc0 = solver.accuracy(item["start"], item["truth"])
    start_text = a.to_text(item["start"])
    unchanged = sum(cd == start_text for cd in cands)
    cands = [cd for cd in cands if cd != start_text]  # an unchanged text is not a repair (T = 1 trivially)
    for cd in cands:
        rx = a.to_numbers(cd, cleaned=True)
        kf = keyfit.fit(item["type"], item["cipher"], rx, sc)
        new, _ = keyfit.apply(item["type"], item["cipher"], kf, sc)
        acc1 = solver.accuracy(new, item["truth"])
        rows.append({"model": model, "type": item["type"], "q": item["q"], "status": "ok",
                     "T": round(kf.T, 4), "acc_start": round(acc0, 4), "acc_after": round(acc1, 4),
                     "cand_acc": round(solver.accuracy(rx, item["truth"]), 4),
                     "label": "helps" if acc1 > acc0 + 1e-9 else ("neutral" if abs(acc1 - acc0) < 1e-9 else "harms"),
                     "hallucination": solver.accuracy(rx, item["truth"]) < 0.5})
    if not cands:
        rows.append({"model": model, "type": item["type"], "q": item["q"],
                     "status": "unchanged" if unchanged else "format"})
    return rows


def sweep(rows):
    """Per threshold: accepted / recovered / damaged counts, precision, recall, FPR."""
    lab = [r for r in rows if r.get("status") == "ok" and r["label"] != "neutral"]
    pos = sum(r["label"] == "helps" for r in lab)
    neg = sum(r["label"] == "harms" for r in lab)
    out = []
    for t in THRESHOLDS:
        acc = [r for r in lab if r["T"] >= t]
        tp = sum(r["label"] == "helps" for r in acc)
        fp = sum(r["label"] == "harms" for r in acc)
        damaged_correct = sum(1 for r in acc if r["label"] == "harms" and r["acc_start"] >= C.SUCCESS)
        recovered = sum(1 for r in acc if r["label"] == "helps" and r["acc_after"] >= C.SUCCESS and r["acc_start"] < C.SUCCESS)
        out.append({"threshold": t, "accepted": len(acc), "tp_helps": tp, "fp_harms": fp,
                    "precision": round(tp / len(acc), 4) if acc else 1.0,
                    "recall_tpr": round(tp / pos, 4) if pos else 0.0, "fpr": round(fp / neg, 4) if neg else 0.0,
                    "recovered_texts": recovered, "damaged_correct_texts": damaged_correct,
                    "hallucinations_accepted": sum(1 for r in acc if r["hallucination"])})
    return out, pos, neg


def choose(sw, min_precision=0.95):
    ok = [s for s in sw if s["precision"] >= min_precision and s["accepted"] > 0]
    if not ok:
        return max(sw, key=lambda s: s["precision"])["threshold"]
    best = max(s["recall_tpr"] for s in ok)
    return min(s["threshold"] for s in ok if s["recall_tpr"] == best)


def lm_stats(sc, alphabet, n=200):
    smp = cp.WindowSampler("calibration", alphabet, seed=77)
    a = alph.get(alphabet)
    v = [sc.full(a.to_numbers(w["text"], cleaned=True)) for w in smp.sample(100, n)]
    return {"mu": round(float(np.mean(v)), 4), "sd": round(float(np.std(v)), 4)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", default="ollama:qwen2.5:3b,ollama:gemma2:2b,gemini:gemini-3.8-flash")
    ap.add_argument("--n", type=int, default=6, help="samples per type x corruption level")
    ap.add_argument("--n-test", type=int, default=3)
    ap.add_argument("--alphabet", default="TR26")
    ap.add_argument("--threads", type=int, default=3)
    args = ap.parse_args()
    a = alph.get(args.alphabet)
    sc = scoring.preset(scoring.STRONG, a.name)
    models = args.models.split(",")
    plots.assign(models)
    results = {}
    for split, n, seed in (("calibration", args.n, 404), ("test", args.n_test, 505)):
        items = make_items(split, a.name, n, seed)
        rows = []

        def run(model):
            out = []
            # local models one request at a time (single GPU); API models in parallel threads
            th = 1 if model.startswith("ollama:") else args.threads
            with ThreadPoolExecutor(th) as ex:
                for rr in ex.map(lambda it: evaluate(it, model, sc, f"e4_{split}"), items):
                    out += rr
            return out

        with ThreadPoolExecutor(len(models)) as ex:
            for rr in ex.map(run, models):
                rows += rr
        results[split] = rows
        C.write_csv(C.out("e4", f"candidates_{split}.csv"), rows)

    sw, pos, neg = sweep(results["calibration"])
    thr = choose(sw)
    sw_test, pos_t, neg_t = sweep(results["test"])
    C.write_csv(C.out("e4", "threshold_sweep_calibration.csv"), sw)
    C.write_csv(C.out("e4", "threshold_sweep_test.csv"), sw_test)
    per_model = []
    for m in models:
        s, p, n_ = sweep([r for r in results["calibration"] if r["model"] == m])
        row = next(x for x in s if x["threshold"] == thr)
        cal = [r for r in results["calibration"] if r["model"] == m]
        per_model.append({"model": m, "candidates": len([r for r in cal if r.get("status") == "ok"]),
                          "hallucinations": sum(1 for r in cal if r.get("hallucination")),
                          "helps": p, "harms": n_, "precision_at_thr": row["precision"], "recall_at_thr": row["recall_tpr"],
                          "statuses": ",".join(sorted({r["status"] for r in cal}))})
    C.write_csv(C.out("e4", "per_model.csv"), per_model)
    # ROC / PR
    roc_x = {"kalibrasyon": [s["fpr"] for s in sw], "test": [s["fpr"] for s in sw_test]}
    roc_y = {"kalibrasyon": [s["recall_tpr"] for s in sw], "test": [s["recall_tpr"] for s in sw_test]}
    pick = next(s for s in sw if s["threshold"] == thr)
    plots.curve(C.out("e4", "roc.png"), roc_x, roc_y, "ROC: 'T ≥ eşik ise kabul et'", "yanlış pozitif oranı (zarar veren kabul)",
                "doğru pozitif oranı (yardım eden kabul)", diag=True, marks={"kalibrasyon": (pick["fpr"], pick["recall_tpr"], f"eşik {thr:.2f}")})
    plots.curve(C.out("e4", "pr.png"), {k: [s["recall_tpr"] for s in v] for k, v in (("kalibrasyon", sw), ("test", sw_test))},
                {k: [s["precision"] for s in v] for k, v in (("kalibrasyon", sw), ("test", sw_test))},
                "Kesinlik-duyarlılık", "duyarlılık", "kesinlik", marks={"kalibrasyon": (pick["recall_tpr"], pick["precision"], f"eşik {thr:.2f}")})
    # T distribution: hallucinations vs genuine repairs
    hal = [r["T"] for r in results["calibration"] if r.get("status") == "ok" and r["hallucination"]]
    gen = [r["T"] for r in results["calibration"] if r.get("status") == "ok" and not r["hallucination"]]
    cal = {"threshold": thr, "min_precision": 0.95, "source": "E4 calibration documents",
           "positives": pos, "negatives": neg, "hallucinations": len(hal),
           "T_hallucination_p95": round(float(np.percentile(hal, 95)), 4) if hal else None,
           "T_genuine_p05": round(float(np.percentile(gen, 5)), 4) if gen else None,
           "test_at_threshold": next(s for s in sw_test if s["threshold"] == thr),
           "lm": {a.name: lm_stats(sc, a.name)}}
    old = C.read_json(loop.CAL_FILE) if os.path.exists(loop.CAL_FILE) else {}
    old.update(cal)
    C.write_json(loop.CAL_FILE, old)
    C.write_json(C.out("e4", "calibration.json"), cal)
    print(cal)
    for s in sw:
        print(s)
    print("Gemini/API spend so far: $%.3f" % providers.BUDGET.spent)


if __name__ == "__main__":
    main()
