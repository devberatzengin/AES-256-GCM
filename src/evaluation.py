"""Academic evaluation: cross-validation, confusion matrix, comparison with a baseline
method, and feature importances. Outputs are written to eval_*.csv files.

All training/validation samples are generated from the training corpus; all test samples
come from the test text that is not part of the model.
"""
import csv
import os
import random

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedKFold, cross_val_score

import breaker
import classic
import language_model
OUTPUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output")


def make_samples(text, n_samples, rnd):
    X, y = [], []
    for ctype in breaker.TYPES:
        for _ in range(n_samples):
            n = rnd.randint(40, 500)
            m = breaker.window(text, n, rnd)
            X.append(breaker.features(breaker.encrypt_type(m, ctype, breaker.random_key(ctype, rnd))))
            y.append(ctype)
    return np.array(X), np.array(y)


def main():
    os.makedirs(OUTPUT, exist_ok=True)
    rnd = random.Random(2026)
    training = language_model.training_text()

    # 1) 5-fold cross-validation (on samples generated from the training corpus)
    X, y = make_samples(training, 300, rnd)
    clf = RandomForestClassifier(n_estimators=300, min_samples_leaf=2, random_state=7, n_jobs=-1)
    folds = StratifiedKFold(n_splits=5, shuffle=True, random_state=7)
    scores = cross_val_score(clf, X, y, cv=folds)
    print(f"5-fold cross-validation: %{100 * scores.mean():.1f} ± %{100 * scores.std():.1f}")

    # 2) Feature importances
    clf.fit(X, y)
    importances = sorted(zip(breaker.FEATURE_NAMES, clf.feature_importances_), key=lambda kv: -kv[1])

    # 3) Confusion matrix (on the test text not in the model, 100 letters)
    test = language_model.test_text()
    classes = breaker.TYPES
    M = {g: {t: 0 for t in classes} for g in classes}
    for ctype in classes:
        for _ in range(80):
            m = breaker.window(test, 100, rnd)
            c = breaker.encrypt_type(m, ctype, breaker.random_key(ctype, rnd))
            M[ctype][next(iter(breaker.predict_type(c)))] += 1

    # 4) Baseline (frequency only) vs language model — Vigenere, by length
    correct = lambda a, b: max(sum(x == y for x, y in zip((a[s:] + a[:s]), b)) / len(b) for s in range(-7, 8))
    comparison = []
    for n in [50, 100, 200]:
        baseline = lm = 0
        for _ in range(60):
            m = breaker.window(test, n, rnd)
            k = breaker.random_key("vigenere", rnd)
            c = classic.vigenere_encrypt(m, k)
            baseline += correct(classic.vigenere_break(c, "tr")[1], classic.clean(m)) >= 0.9
            lm += correct(breaker.vigenere_break(c)[1], classic.clean(m)) >= 0.9
        comparison.append({"length": n, "baseline_freq": baseline / 60, "language_model": lm / 60})
        print(f"Vigenère n={n}: frequency %{100*baseline/60:.0f}  language model %{100*lm/60:.0f}")

    # 5) Confidence calibration: precision/recall threshold sweep.
    #    Breakable ciphers (should decrypt -> accept) are mixed with unbreakable/garbage
    #    (wrong decrypt -> reject). For each sample (confidence, correct) is collected.
    samples = []  # (confidence, is_correct)
    def add_sample(c, m, brk):
        _, dec = brk(c)
        g = breaker.confidence_score(language_model.model().score_text(dec))
        d = correct(classic.clean(dec), classic.clean(m)) >= 0.9
        samples.append((g, d))
    for _ in range(40):
        m = breaker.window(test, 120, rnd)
        add_sample(classic.caesar_encrypt(m, rnd.randrange(1, 26)), m, breaker.caesar_break)
        vk = breaker.random_key("vigenere", rnd)
        add_sample(classic.vigenere_encrypt(m, vk), m, breaker.vigenere_break)
        a = breaker.random_key("affine", rnd)
        add_sample(classic.affine_encrypt(m, a[0], a[1]), m, breaker.affine_break)
        s7 = breaker.random_key("transposition", rnd)
        add_sample(classic.transposition_encrypt(m, s7), m, breaker.transposition_break)
    for _ in range(30):  # unbreakable: Playfair (usually not solved with the small corpus) -> expect reject
        m = breaker.window(test, 200, rnd)
        pk = breaker.random_key("playfair", rnd)
        add_sample(classic.playfair_encrypt(m, pk), m, breaker.playfair_break)
    for _ in range(40):  # non-cipher garbage: failed break -> expect reject
        g = "".join(rnd.choice(classic.ALPHABET) for _ in range(120))
        samples.append((breaker.confidence_score(language_model.model().score_text(g)), False))
    total_correct = sum(d for _, d in samples)
    pr = []
    for t in sorted({round(g, 3) for g, _ in samples} | {breaker.calibration()["threshold"]}):
        accepted = [(g, d) for g, d in samples if g >= t]
        if not accepted:
            continue
        precision = sum(d for _, d in accepted) / len(accepted)
        recall = sum(d for _, d in accepted) / total_correct if total_correct else 0.0
        pr.append({"threshold": round(t, 3), "precision": round(precision, 3), "recall": round(recall, 3),
                   "accepted_count": len(accepted)})
    selected = breaker.calibration()["threshold"]
    pick = min(pr, key=lambda r: abs(r["threshold"] - selected))
    print(f"\nConfidence threshold (calibrated) = {selected:.3f}: precision %{100*pick['precision']:.0f}  recall %{100*pick['recall']:.0f}")
    with open(os.path.join(OUTPUT, "eval_confidence_pr.csv"), "w", newline="") as fcsv:
        w = csv.DictWriter(fcsv, fieldnames=["threshold", "precision", "recall", "accepted_count"])
        w.writeheader(); w.writerows(pr)

    # 6) Vigenere key length: Kasiski vs Friedman vs column IoC accuracy
    top3 = lambda d: [L for L, _ in sorted(d.items(), key=lambda kv: -kv[1])[:3]]
    length_rows = []
    for n in [100, 200, 400]:
        kas = fri = col = 0
        trials = 40
        for _ in range(trials):
            L = rnd.randint(3, 8)
            k = "".join(rnd.choice(classic.ALPHABET) for _ in range(L))
            c = classic.vigenere_encrypt(breaker.window(test, n, rnd), k)
            a = classic.vigenere_length_analysis(c)
            kas += L in top3(a["kasiski"])          # is the correct length among the top 3 candidates
            col += L in top3(a["column_ioc"])
            fri += abs(a["friedman"] - L) <= 1       # Friedman is coarse: +/-1 tolerance
        length_rows.append({"length": n, "kasiski_top3": round(kas / trials, 3),
                            "column_ioc_top3": round(col / trials, 3), "friedman_pm1": round(fri / trials, 3)})
        print(f"Length n={n}: Kasiski(top3) %{100*kas/trials:.0f}  column IoC(top3) %{100*col/trials:.0f}  Friedman(+/-1) %{100*fri/trials:.0f}")
    with open(os.path.join(OUTPUT, "eval_keylength.csv"), "w", newline="") as fcsv:
        w = csv.DictWriter(fcsv, fieldnames=["length", "kasiski_top3", "column_ioc_top3", "friedman_pm1"])
        w.writeheader(); w.writerows(length_rows)

    with open(os.path.join(OUTPUT, "eval_crossval.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["fold", "accuracy"])
        for i, s in enumerate(scores, 1):
            w.writerow([i, round(float(s), 4)])
        w.writerow(["mean", round(float(scores.mean()), 4)])
        w.writerow(["std", round(float(scores.std()), 4)])
    with open(os.path.join(OUTPUT, "eval_feature_importance.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["feature", "importance"])
        w.writerows([(name, round(float(v), 4)) for name, v in importances])
    with open(os.path.join(OUTPUT, "eval_confusion.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["actual"] + classes)
        for g in classes:
            w.writerow([g] + [M[g][t] for t in classes])
    with open(os.path.join(OUTPUT, "eval_baseline_vs_lm.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(comparison[0])); w.writeheader(); w.writerows(comparison)

    print("\nFeature importances:")
    for name, v in importances:
        print(f"  {name:24} {v:.3f}")
    print("\nConfusion matrix (row=actual, col=predicted, 100 letters, 80 trials):")
    print("  " + " ".join(f"{t[:4]:>5}" for t in classes))
    for g in classes:
        print(f"  {g[:12]:12} " + " ".join(f"{M[g][t]:5}" for t in classes))


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    main()
