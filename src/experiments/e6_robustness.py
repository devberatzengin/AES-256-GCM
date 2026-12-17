"""E6 - Robustness and generalisation.

(a) Noise: 0 / 1 / 3 / 5 % character noise on the CIPHERTEXT (each noisy position is either
    replaced by a random letter or deleted). Strong breaker vs verified LLM loop (marked, top-3).
    Deletions shift the text, so accuracy is the alignment ratio (difflib) with the true plaintext.
(b) Out-of-domain: type recognition and breaking on OOD documents (old literary Turkish poetry,
    technical programming text) versus in-domain test documents.
(c) Crib: known 7-letter plaintext fragment (position unknown) versus no crib, short texts.
Outputs: output/v2/e6/*.csv|png
"""
from __future__ import annotations

import argparse
import difflib
import os
import random
import sys
import zlib
from concurrent.futures import ThreadPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from experiments import common as C  # noqa: E402
from experiments import plots  # noqa: E402
from experiments.e3_llm import best_classifier  # noqa: E402

import alphabet as alph  # noqa: E402
import ciphers  # noqa: E402
import scoring  # noqa: E402
import solver  # noqa: E402
from corpus import corpus as cp  # noqa: E402
from repair import loop  # noqa: E402

NOISE = [0.0, 0.01, 0.03, 0.05]
NOISE_CELLS = [("substitution", 200), ("vigenere", 80)]
OOD_TYPES = ["caesar", "affine", "vigenere", "beaufort", "autokey", "substitution", "transposition", "playfair", "plain"]
CRIB_CELLS = [("vigenere", 30), ("vigenere", 50), ("autokey", 40), ("substitution", 80), ("substitution", 100)]


def align_acc(pred: str, truth: str) -> float:
    if not truth:
        return 0.0
    sm = difflib.SequenceMatcher(None, pred, truth, autojunk=False)
    return sum(b.size for b in sm.get_matching_blocks()) / len(truth)


def noise_task(args):
    task, = args
    a = alph.TR26
    sc = scoring.preset(scoring.STRONG, "TR26")
    clf = best_classifier("TR26")
    c = np.asarray(task["noisy"])
    probs = clf.proba(c)
    res = solver.solve(c, sc, probs)
    return {**task, "pred_type": res["type"], "solution": res["solution"],
            "breaker_acc": align_acc(a.to_text(res["solution"].plain), a.to_text(task["truth"]))}


def run_noise(n, seed, models):
    a = alph.TR26
    rnd = random.Random(seed)
    tasks = []
    for ci, (t, L) in enumerate(NOISE_CELLS):
        smp = cp.WindowSampler("test", "TR26", seed=seed + ci)
        wins = smp.sample(L, n)
        for rate in NOISE:
            for i, w in enumerate(wins):  # the same plaintexts at every noise level (paired)
                x = a.to_numbers(w["text"], cleaned=True)
                key = ciphers.random_key(t, a.m, random.Random(seed * 1000 + ci * 100 + i))
                c = ciphers.encrypt(x, t, key, a.m)
                tasks.append({"type": t, "length": L, "rate": rate, "i": i, "truth": x,
                              "noisy": ciphers.add_noise(c, rate, a.m, random.Random(rnd.random()))})
    base = C.pmap(noise_task, [(t,) for t in tasks])
    rows = [{"method": "Güçlü çözücü", "type": b["type"], "length": b["length"], "rate": b["rate"], "i": b["i"],
             "acc": round(b["breaker_acc"], 4), "ok": b["breaker_acc"] >= C.SUCCESS} for b in base]
    sc = scoring.preset(scoring.STRONG, "TR26")

    def hyb(model, b):
        cfg = loop.RepairConfig(model=model, mode="marked", k=3, experiment="e6_noise", timeout=90,
                                meta={"type": b["type"], "rate": b["rate"], "i": b["i"]})
        r = loop.repair(b["noisy"], b["pred_type"], b["solution"], sc, cfg)
        acc = align_acc(a.to_text(r["plain"]), a.to_text(b["truth"]))
        return {"method": f"Çözücü+LLM ({model.split(':', 1)[1]})", "type": b["type"], "length": b["length"],
                "rate": b["rate"], "i": b["i"], "acc": round(acc, 4), "ok": acc >= C.SUCCESS}

    for model in models:
        th = 1 if model.startswith("ollama:") else 4
        with ThreadPoolExecutor(th) as ex:
            rows += list(ex.map(lambda b: hyb(model, b), base))
    C.write_csv(C.out("e6", "noise_samples.csv"), rows)
    summ = C.summarise(rows, ["method", "type", "length", "rate"])
    C.write_csv(C.out("e6", "noise_summary.csv"), summ)
    methods = sorted({r["method"] for r in rows}, key=lambda m: (m != "Güçlü çözücü", m))
    plots.assign(methods)
    for t, L in NOISE_CELLS:
        series, bands = {}, {}
        for m in methods:
            ss = [next(s for s in summ if s["method"] == m and s["type"] == t and s["length"] == L and s["rate"] == r) for r in NOISE]
            series[m] = [s["success"] for s in ss]
            bands[m] = ([s["ci_low"] for s in ss], [s["ci_high"] for s in ss])
        plots.lines(C.out("e6", f"noise_{t}_{L}.png"), [f"%{int(r * 100)}" for r in NOISE], series,
                    f"Gürültü dayanıklılığı — {t} {L} harf", "şifreli metin gürültüsü", "başarı oranı", bands=bands)
    return summ


def ood_task(args):
    t, L, split, i, text = args
    a = alph.TR26
    sc = scoring.preset(scoring.STRONG, "TR26")
    clf = best_classifier("TR26")
    rnd = random.Random(zlib.crc32(f"{t}|{L}|{split}|{i}".encode()))  # deterministic across processes
    x = a.to_numbers(text, cleaned=True)
    key = ciphers.random_key(t, a.m, rnd)
    c = ciphers.encrypt(x, t, key, a.m)
    probs = clf.proba(c)
    pred = next(iter(probs))
    s = solver.break_as(c, t, sc) if t != "plain" else None
    acc = solver.accuracy(s.plain, ciphers.canonical_plain(x, t, key, a.m)) if s else 1.0
    return {"split": split, "type": t, "length": L, "i": i, "type_ok": pred == t, "acc": round(acc, 4), "ok": acc >= C.SUCCESS}


def run_ood(n, seed):
    jobs = []
    for split in ("test", "ood"):
        for ti, t in enumerate(OOD_TYPES):
            for L in (100, 200):
                smp = cp.WindowSampler(split, "TR26", seed=seed + 11 * ti + L)
                for i, w in enumerate(smp.sample(L, n)):
                    jobs.append((t, L, split, i, w["text"]))
    rows = C.pmap(ood_task, jobs)
    C.write_csv(C.out("e6", "ood_samples.csv"), rows)
    out = []
    for split in ("test", "ood"):
        for t in OOD_TYPES:
            rs = [r for r in rows if r["split"] == split and r["type"] == t]
            out.append({"split": split, "type": t, "n": len(rs), "type_acc": round(np.mean([r["type_ok"] for r in rs]), 4),
                        "break_success": round(np.mean([r["ok"] for r in rs]), 4)})
    C.write_csv(C.out("e6", "ood_summary.csv"), out)
    plots.assign(["alan içi test", "alan dışı"])
    plots.grouped_bars(C.out("e6", "ood_type_accuracy.png"), OOD_TYPES,
                       {"alan içi test": [r["type_acc"] for r in out if r["split"] == "test"],
                        "alan dışı": [r["type_acc"] for r in out if r["split"] == "ood"]},
                       "Tür tanıma: alan içi vs alan dışı (100-200 harf)", "doğruluk")
    plots.grouped_bars(C.out("e6", "ood_break_success.png"), OOD_TYPES,
                       {"alan içi test": [r["break_success"] for r in out if r["split"] == "test"],
                        "alan dışı": [r["break_success"] for r in out if r["split"] == "ood"]},
                       "Kırma başarısı: alan içi vs alan dışı (tür biliniyor)", "başarı oranı")
    return out


def crib_task(args):
    t, L, i, text, seed = args
    a = alph.TR26
    sc = scoring.preset(scoring.STRONG, "TR26")
    rnd = random.Random(seed)
    x = a.to_numbers(text, cleaned=True)
    key = ciphers.random_key(t, a.m, rnd)
    c = ciphers.encrypt(x, t, key, a.m)
    p = rnd.randrange(0, len(x) - 7)
    crib = x[p:p + 7]
    r0 = solver.accuracy(solver.break_as(c, t, sc).plain, x)
    r1 = solver.accuracy(solver.break_as(c, t, sc, crib=crib).plain, x)
    return [{"type": t, "length": L, "i": i, "crib": "yok", "acc": round(r0, 4), "ok": r0 >= C.SUCCESS},
            {"type": t, "length": L, "i": i, "crib": "7 harf", "acc": round(r1, 4), "ok": r1 >= C.SUCCESS}]


def run_crib(n, seed):
    jobs = []
    for ci, (t, L) in enumerate(CRIB_CELLS):
        smp = cp.WindowSampler("test", "TR26", seed=seed + 7 * ci)
        for i, w in enumerate(smp.sample(L, n)):
            jobs.append((t, L, i, w["text"], seed * 100 + ci * 1000 + i))
    rows = sum(C.pmap(crib_task, jobs), [])
    C.write_csv(C.out("e6", "crib_samples.csv"), rows)
    summ = C.summarise(rows, ["type", "length", "crib"])
    C.write_csv(C.out("e6", "crib_summary.csv"), summ)
    labels = [f"{t} {L}" for t, L in CRIB_CELLS]
    plots.assign(["crib yok", "7 harflik crib"])
    get = lambda cr: [next(s["success"] for s in summ if s["type"] == t and s["length"] == L and s["crib"] == cr) for t, L in CRIB_CELLS]
    plots.grouped_bars(C.out("e6", "crib.png"), labels, {"crib yok": get("yok"), "7 harflik crib": get("7 harf")},
                       "Bilinen düz metin parçası (crib) etkisi", "başarı oranı")
    return summ


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--parts", default="noise,ood,crib")
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--seed", type=int, default=6060)
    ap.add_argument("--models", default="ollama:qwen2.5:3b,gemini:gemini-3.8-flash")
    args = ap.parse_args()
    parts = args.parts.split(",")
    if "ood" in parts:
        print(run_ood(args.n, args.seed))
    if "crib" in parts:
        print(run_crib(args.n, args.seed))
    if "noise" in parts:
        print(run_noise(args.n, args.seed, [m for m in args.models.split(",") if m]))


if __name__ == "__main__":
    main()
