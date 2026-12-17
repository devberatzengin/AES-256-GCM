"""E0 - Corpus: size per split / domain, leakage checks, language-model cross-entropy.

Outputs (output/v2/e0/): corpus_stats.csv, leakage.json, lm_entropy.csv, lm_entropy.png
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from experiments import common as C  # noqa: E402
from experiments import plots  # noqa: E402

import alphabet as alph  # noqa: E402
import ngram  # noqa: E402
from corpus import corpus as cp  # noqa: E402


def leakage() -> dict:
    s = cp.splits()
    sets = {k: set(v) for k, v in s.items()}
    pairs = {f"{a}&{b}": len(sets[a] & sets[b]) for a in sets for b in sets if a < b}
    # disjoint windows: draw many windows from the test split and check pairwise overlap
    smp = cp.WindowSampler("test", "TR26", seed=1)
    ws = smp.sample(150, 200) + smp.sample(60, 200)
    overlaps = 0
    by_doc = {}
    for w in ws:
        by_doc.setdefault(w["doc_id"], []).append((w["start"], w["start"] + len(w["text"])))
    for iv in by_doc.values():
        iv.sort()
        overlaps += sum(1 for a, b in zip(iv, iv[1:]) if b[0] < a[1])
    # exact-substring leakage: 40-letter test windows found verbatim in the training text
    train = cp.text("train", "TR26")
    probe = cp.WindowSampler("test", "TR26", seed=2).sample(40, 300)
    verbatim = sum(1 for w in probe if w["text"] in train)
    return {"document_intersections": pairs, "window_overlaps_in_400_samples": overlaps,
            "test_windows_found_verbatim_in_train(40 letters, of 300)": verbatim}


def entropy_table() -> list[dict]:
    rows = []
    for a_name in ("TR26", "TR29"):
        a = alph.get(a_name)
        for split in ("calibration", "test", "ood"):
            seqs = [a.to_numbers(t, cleaned=True) for _, _, t in cp.cleaned(split, a_name)]
            for order in (3, 4, 5):
                lm = ngram.model(a_name, order)
                rows.append({"alphabet": a_name, "split": split, "model": f"kn{order}",
                             "cross_entropy_bits": round(lm.cross_entropy_bits(seqs), 4)})
            if a_name == "TR26":
                leg = ngram.LegacyTrigram()
                rows.append({"alphabet": a_name, "split": split, "model": "legacy3",
                             "cross_entropy_bits": round(ngram.KNModel.cross_entropy_bits(leg, seqs), 4)})
    return rows


def main():
    stats = cp.stats()
    C.write_csv(C.out("e0", "corpus_stats.csv"), stats)
    lk = leakage()
    C.write_json(C.out("e0", "leakage.json"), lk)
    ent = entropy_table()
    C.write_csv(C.out("e0", "lm_entropy.csv"), ent)
    models = ["legacy3", "kn3", "kn4", "kn5"]
    plots.assign(models)
    groups = ["TR26 kalibrasyon", "TR26 test", "TR26 alan dışı", "TR29 kalibrasyon", "TR29 test", "TR29 alan dışı"]
    key = {("TR26", "calibration"): 0, ("TR26", "test"): 1, ("TR26", "ood"): 2,
           ("TR29", "calibration"): 3, ("TR29", "test"): 4, ("TR29", "ood"): 5}
    series = {m: [float("nan")] * 6 for m in models}  # legacy3 exists only for TR26
    for r in ent:
        series[r["model"]][key[(r["alphabet"], r["split"])]] = r["cross_entropy_bits"]
    plots.grouped_bars(C.out("e0", "lm_entropy.png"), groups, series,
                       "Dil modeli çapraz entropisi (bit/harf, düşük = iyi)", "bit / harf", ylim=(0, 5))
    print(lk)
    for r in ent:
        print(r)


if __name__ == "__main__":
    main()
