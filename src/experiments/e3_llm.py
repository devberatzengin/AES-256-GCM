"""E3 - Main LLM experiment: LLM alone vs strong breaker vs verified repair loop (several models).

Cells: the "hard frontier" found by E2 (output/v2/e2/frontier.json): cipher / length cells where
the strong statistical baseline solves roughly 20-80%. n = 30 disjoint TEST windows per cell.

Conditions per sample and model:
  alone          the LLM alone (cipher type and key unknown), same wall-clock and token budget
  baseline       strong breaker pipeline: best type classifier (E1) + v2 solver (model-independent)
  plain_k1       baseline + repair loop, plain prompt, 1 candidate
  marked_k1      baseline + repair loop, confidence-marked prompt, 1 candidate
  marked_k3      baseline + repair loop, marked prompt, top-3 candidates, key-based selection
Statuses are kept apart: solved / wrong / timeout / format (unusable answer) / error.
All prompts and raw answers: output/v2/llm_logs/e3/<model>.jsonl (replayed on re-runs).
Outputs: output/v2/e3/baseline.pkl, samples_<model>.csv, summary.csv, mcnemar.csv, figures.
"""
from __future__ import annotations

import argparse
import os
import pickle
import random
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from experiments import common as C  # noqa: E402
from experiments import plots  # noqa: E402

import alphabet as alph  # noqa: E402
import ciphers  # noqa: E402
import scoring  # noqa: E402
import solver  # noqa: E402
from classifiers import models as M  # noqa: E402
from corpus import corpus as cp  # noqa: E402
from llm import providers  # noqa: E402
from repair import loop  # noqa: E402

CONDITIONS = ["alone", "plain_k1", "marked_k1", "marked_k3"]
COND_CFG = {"plain_k1": ("plain", 1), "marked_k1": ("marked", 1), "marked_k3": ("marked", 3)}
COND_NAMES = {"baseline": "Güçlü çözücü", "alone": "LLM tek başına", "plain_k1": "Çözücü+LLM (düz)",
              "marked_k1": "Çözücü+LLM (işaretli)", "marked_k3": "Çözücü+LLM (işaretli, top-3)"}
KEYLEN = {"vigenere_long": (10, 14)}


def base_type(v):
    return "vigenere" if v == "vigenere_long" else v


def best_classifier(alphabet):
    import json
    p = os.path.join(M.MODEL_DIR, "best.json")
    kind = json.load(open(p)).get(alphabet, "rf") if os.path.exists(p) else "rf"
    return M.load(kind, alphabet)


def run_baseline(task):
    a = alph.get(task["alphabet"])
    sc = scoring.preset(scoring.STRONG, a.name)
    clf = best_classifier(a.name)
    c = np.asarray(task["cipher"])
    t0 = time.time()
    probs = clf.proba(c)
    res = solver.solve(c, sc, probs)
    sol = res["solution"]
    return {**task, "pred_type": res["type"], "probs": probs, "solution": sol,
            "baseline_acc": solver.accuracy(sol.plain, task["truth"]), "baseline_s": round(time.time() - t0, 2)}


def make_tasks(cells, n, seed, alphabet="TR26", split="test"):
    a = alph.get(alphabet)
    rnd = random.Random(seed)
    tasks = []
    for ci, cell in enumerate(cells):
        v, L = cell["variant"], int(cell["length"])
        t = base_type(v)
        smp = cp.WindowSampler(split, alphabet, seed=seed + 37 * ci)
        for i, w in enumerate(smp.sample(L, n)):
            x = a.to_numbers(w["text"], cleaned=True)
            key = ciphers.random_key(t, a.m, rnd, KEYLEN.get(v, (3, 8)))
            c = ciphers.encrypt(x, t, key, a.m)
            tasks.append({"variant": v, "type": t, "length": L, "i": i, "doc_id": w["doc_id"], "alphabet": alphabet,
                          "cipher": c, "truth": ciphers.canonical_plain(x, t, key, a.m)})
    return tasks


def classify_alone(res, truth, a):
    if res["status"] != "ok":
        return res["status"]
    p = a.to_numbers(res["plain"], cleaned=True)
    if len(p) == 0:
        return "format"
    if len(p) != len(truth):
        # a correct decryption of different length (dropped letters) still counts if nearly all match
        import difflib
        r = difflib.SequenceMatcher(None, a.to_text(p), a.to_text(truth), autojunk=False).ratio()
        return "solved" if r >= C.SUCCESS else "wrong"
    return "solved" if solver.accuracy(p, truth) >= C.SUCCESS else "wrong"


def run_sample(b, model, conditions, experiment, timeout_alone, timeout_repair):
    a = alph.get(b["alphabet"])
    sc = scoring.preset(scoring.STRONG, a.name)
    truth = np.asarray(b["truth"])
    meta = {"variant": b["variant"], "length": b["length"], "i": b["i"]}
    rows = []
    for cond in conditions:
        t0 = time.time()
        if cond == "alone":
            r = loop.llm_alone(a.to_text(b["cipher"]), a, model, timeout=timeout_alone, experiment=experiment,
                               meta={**meta, "cond": cond})
            status = classify_alone(r, truth, a)
            p = a.to_numbers(r["plain"], cleaned=True)
            acc = solver.accuracy(p, truth) if len(p) == len(truth) else 0.0
            rows.append({"cond": cond, "status": status, "ok": status == "solved", "acc": round(acc, 4),
                         "calls": 1, "accepted_rounds": 0, "T_max": "", "seconds": round(time.time() - t0, 1)})
            continue
        mode, k = COND_CFG[cond]
        cfg = loop.RepairConfig(model=model, mode=mode, k=k, timeout=timeout_repair, experiment=experiment,
                                meta={**meta, "cond": cond})
        r = loop.repair(b["cipher"], b["pred_type"], b["solution"], sc, cfg)
        acc = solver.accuracy(r["plain"], truth)
        sts = r["statuses"]
        status = "timeout" if "timeout" in sts else ("error" if "error" in sts else
                 ("solved" if acc >= C.SUCCESS else "wrong"))
        if status in ("timeout", "error") and acc >= C.SUCCESS:
            status = "solved"  # the breaker's answer stands when the LLM fails
        tm = [e.get("T_max") for e in r["log"] if e.get("T_max") is not None]
        rows.append({"cond": cond, "status": status, "ok": acc >= C.SUCCESS, "acc": round(acc, 4),
                     "calls": len(sts), "accepted_rounds": sum(bool(e.get("accepted")) for e in r["log"]),
                     "T_max": max(tm) if tm else "", "rejected_by_T": sum("T <" in str(e.get("reason", "")) for e in r["log"]),
                     "seconds": round(time.time() - t0, 1)})
    base = {"model": model, "variant": b["variant"], "length": b["length"], "i": b["i"], "doc_id": b["doc_id"],
            "pred_type": b["pred_type"], "true_type": b["type"], "baseline_acc": round(b["baseline_acc"], 4),
            "baseline_ok": b["baseline_acc"] >= C.SUCCESS}
    return [{**base, **r} for r in rows]


def summarise(all_rows, baselines):
    out = []
    groups = {}
    for r in all_rows:
        groups.setdefault((r["model"], r["variant"], int(r["length"]), r["cond"]), []).append(r)
    for (model, v, L, cond), rs in sorted(groups.items()):
        k = sum(bool(r["ok"]) for r in rs)
        lo, hi = C.wilson(k, len(rs))
        st = {s: sum(r["status"] == s for r in rs) for s in ("solved", "wrong", "timeout", "format", "error")}
        out.append({"model": model, "variant": v, "length": L, "cond": cond, "n": len(rs),
                    "success": round(k / len(rs), 4), "ci_low": round(lo, 4), "ci_high": round(hi, 4),
                    "mean_acc": round(float(np.mean([float(r["acc"]) for r in rs])), 4), **st})
    cells = {}
    for b in baselines:
        cells.setdefault((b["variant"], b["length"]), []).append(b)
    for (v, L), bs in cells.items():
        k = sum(b["baseline_acc"] >= C.SUCCESS for b in bs)
        lo, hi = C.wilson(k, len(bs))
        out.append({"model": "-", "variant": v, "length": L, "cond": "baseline", "n": len(bs),
                    "success": round(k / len(bs), 4), "ci_low": round(lo, 4), "ci_high": round(hi, 4),
                    "mean_acc": round(float(np.mean([b["baseline_acc"] for b in bs])), 4),
                    "solved": k, "wrong": len(bs) - k, "timeout": 0, "format": 0, "error": 0})
    return out


def mcnemar_table(all_rows):
    out = []
    by = {}
    for r in all_rows:
        by.setdefault((r["model"], r["cond"]), {})[(r["variant"], r["length"], r["i"])] = r
    for (model, cond), d in sorted(by.items()):
        keys = sorted(d)
        base = [bool(d[k]["baseline_ok"]) for k in keys]
        cur = [bool(d[k]["ok"]) for k in keys]
        t = C.mcnemar(base, cur)
        out.append({"model": model, "cond": cond, "n": len(keys), "baseline_success": round(np.mean(base), 4),
                    "cond_success": round(np.mean(cur), 4), "gained(b01)": t["b01"], "lost(b10)": t["b10"],
                    "p_value": round(t["p"], 5)})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", default="ollama:qwen2.5:3b,ollama:gemma2:2b,gemini:gemini-3.8-flash")
    ap.add_argument("--conditions", default=",".join(CONDITIONS))
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--seed", type=int, default=3030)
    ap.add_argument("--cells", default="", help="variant:length,... (default: E2 frontier)")
    ap.add_argument("--max-cells", type=int, default=5)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--timeout-alone", type=int, default=120)
    ap.add_argument("--timeout-repair", type=int, default=90)
    ap.add_argument("--tag", default="e3")
    ap.add_argument("--alphabet", default="TR26")
    ap.add_argument("--limit", type=int, default=0, help="LLM runs only on the first N samples of each cell "
                                                          "(same baseline samples, so comparisons stay paired)")
    args = ap.parse_args()
    if args.cells:
        cells = [{"variant": c.split(":")[0], "length": int(c.split(":")[1])} for c in args.cells.split(",")]
    else:
        cells = C.read_json(C.out("e2", "frontier.json"))[: args.max_cells]
    bpath = C.out(args.tag, f"baseline_{args.alphabet}.pkl")
    key = (tuple((c["variant"], int(c["length"])) for c in cells), args.n, args.seed, args.alphabet)
    if os.path.exists(bpath):
        with open(bpath, "rb") as f:
            saved = pickle.load(f)
        baselines = saved["baselines"] if saved.get("key") == key else None
    else:
        baselines = None
    if baselines is None:
        tasks = make_tasks(cells, args.n, args.seed, args.alphabet)
        t0 = time.time()
        baselines = C.pmap(run_baseline, tasks)
        with open(bpath, "wb") as f:
            pickle.dump({"key": key, "baselines": baselines}, f)
        print(f"baseline for {len(baselines)} samples in {time.time() - t0:.0f}s", flush=True)
    conditions = args.conditions.split(",")
    models = [m for m in args.models.split(",") if m]

    def run_model(model):
        th = 1 if model.startswith(("ollama:", "claude-code:")) else args.threads
        if model.startswith("claude-code:"):
            th = 2
        rows = []
        with ThreadPoolExecutor(th) as ex:
            todo = [b for b in baselines if not args.limit or b["i"] < args.limit]
            futs = [ex.submit(run_sample, b, model, conditions, args.tag, args.timeout_alone, args.timeout_repair)
                    for b in todo]
            for i, f in enumerate(futs):
                rows += f.result()
                if (i + 1) % 10 == 0:
                    print(f"{model}: {i + 1}/{len(todo)} samples, spend ${providers.BUDGET.spent:.2f}", flush=True)
        C.write_csv(C.out(args.tag, f"samples_{model.replace(':', '_').replace('/', '_')}.csv"), rows)
        return rows

    all_rows = []
    # local models share one GPU: run them one after another, API models alongside
    local = [m for m in models if m.startswith("ollama:")]
    api = [m for m in models if not m.startswith("ollama:")]
    with ThreadPoolExecutor(2) as ex:
        f_local = ex.submit(lambda: sum((run_model(m) for m in local), []))
        f_api = ex.submit(lambda: sum((run_model(m) for m in api), []))
        all_rows = f_local.result() + f_api.result()
    # merge with rows of other models from earlier runs (each model has its own CSV)
    import glob
    seen = {r["model"] for r in all_rows}
    for p in glob.glob(C.out(args.tag, "samples_*.csv")):
        for r in C.read_csv(p):
            if r["model"] not in seen:
                r["ok"] = r["ok"] == "True"
                r["baseline_ok"] = r["baseline_ok"] == "True"
                r["length"] = int(r["length"])
                r["i"] = int(r["i"])
                all_rows.append(r)
    summ = summarise(all_rows, baselines)
    C.write_csv(C.out(args.tag, "summary.csv"), summ)
    C.write_csv(C.out(args.tag, "mcnemar.csv"), mcnemar_table(all_rows))
    figures(summ, args.tag)
    print(f"done; spend ${providers.BUDGET.spent:.2f}")


def figures(summ, tag):
    models = sorted({s["model"] for s in summ if s["model"] != "-"})
    cells = sorted({(s["variant"], s["length"]) for s in summ})
    labels = [f"{v} {L}" for v, L in cells]
    plots.assign([COND_NAMES[c] for c in ["baseline"] + CONDITIONS])
    for model in models:
        series, errs = {}, {}
        for cond in ["baseline"] + CONDITIONS:
            vals, lo, hi = [], [], []
            for v, L in cells:
                s = next((x for x in summ if x["variant"] == v and x["length"] == L and x["cond"] == cond
                          and (x["model"] == model or cond == "baseline")), None)
                vals.append(s["success"] if s else float("nan"))
                lo.append(s["ci_low"] if s else float("nan"))
                hi.append(s["ci_high"] if s else float("nan"))
            if not all(np.isnan(vals)):
                series[COND_NAMES[cond]] = vals
                errs[COND_NAMES[cond]] = (lo, hi)
        plots.grouped_bars(C.out(tag, f"success_{model.replace(':', '_')}.png"), labels, series,
                           f"Çözme başarısı (≥%90 doğru harf) — {model}", "başarı oranı", errors=errs)
    # model comparison on the best hybrid condition
    plots.assign(models)
    series = {}
    for model in models:
        series[model] = [next((x["success"] for x in summ if x["model"] == model and x["variant"] == v
                               and x["length"] == L and x["cond"] == "marked_k3"), float("nan")) for v, L in cells]
    if series:
        plots.grouped_bars(C.out(tag, "models_marked_k3.png"), labels, series,
                           "Modeller arası: çözücü + LLM (işaretli, top-3)", "başarı oranı")


if __name__ == "__main__":
    main()
