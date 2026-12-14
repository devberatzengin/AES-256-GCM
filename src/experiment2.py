"""Experiment 2: automatic cipher-type recognition and breaking on Turkish texts.

All test texts come from the last corpus paragraphs that are not part of the language
model or the classifier. Outputs:
  exp2_type.csv        : type recognition accuracy by text length
  exp2_confusion.csv   : confusion matrix at 100 letters
  exp2_breaking.csv    : breaking success for type x method x length
Success: at least 90% of the decrypted text's letters are correct.
"""
import csv
import os
import random
import time

import breaker
import classic
import language_model
OUTPUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output")

SEED = 2026
LENGTHS = [30, 50, 100, 200, 400]


def accuracy(a, b):
    """Correct-letter ratio. In columnar transposition the cyclically shifted key gives
    the text shifted by a few letters (still readable, see the paper); so the best of up to
    7-letter cyclic alignments is taken. For other types it has no effect."""
    def ratio(c):
        return sum(x == y for x, y in zip(c, b)) / len(b)
    return max(ratio(a[s:] + a[:s]) for s in range(-7, 8))


def main():
    rnd = random.Random(SEED)
    test = language_model.test_text()
    breaker.classifier()

    # 1) Type recognition
    type_rows, confusion = [], {g: {t: 0 for t in breaker.TYPES} for g in breaker.TYPES}
    for n in LENGTHS:
        correct = total = 0
        for ctype in breaker.TYPES:
            for _ in range(100):
                m = breaker.window(test, n, rnd)
                c = breaker.encrypt_type(m, ctype, breaker.random_key(ctype, rnd))
                pred = next(iter(breaker.predict_type(c)))
                correct += pred == ctype
                total += 1
                if n == 100:
                    confusion[ctype][pred] += 1
        type_rows.append({"length": n, "accuracy": correct / total})
        print(f"type recognition n={n:3}: %{100 * correct / total:.1f}")

    # 2) Breaking: type-specific breaker (when the type is known) + frequency-analysis baseline
    methods = {
        ("caesar", "frequency (chi-square)"): lambda c: classic.caesar_break(c, "tr")[1],
        ("caesar", "language model"): lambda c: breaker.caesar_break(c)[1],
        ("vigenere", "frequency (chi-square)"): lambda c: classic.vigenere_break(c, "tr")[1],
        ("vigenere", "language model"): lambda c: breaker.vigenere_break(c)[1],
        ("substitution", "language model"): lambda c: breaker.substitution_break(c)[1],
        ("transposition", "language model"): lambda c: breaker.transposition_break(c)[1],
        ("end_to_end", "recognition + breaking"): None,
    }
    break_rows = []
    for (ctype, method), fn in methods.items():
        for n in LENGTHS:
            trials = 60 if ctype in ("substitution", "transposition", "end_to_end") else 100
            success, t = 0, time.perf_counter()
            for _ in range(trials):
                m = breaker.window(test, n, rnd)
                actual = rnd.choice(breaker.TYPES[1:]) if ctype == "end_to_end" else ctype
                c = breaker.encrypt_type(m, actual, breaker.random_key(actual, rnd))
                plaintext = breaker.auto_break(c)["plaintext"] if fn is None else fn(c)
                success += accuracy(plaintext, m) >= 0.9
            break_rows.append({"type": ctype, "method": method, "length": n, "success": success / trials,
                               "avg_seconds": (time.perf_counter() - t) / trials})
            print(f"{ctype:15} {method:24} n={n:3}: %{100 * success / trials:.1f}")

    with open(os.path.join(OUTPUT, "exp2_type.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["length", "accuracy"]); w.writeheader(); w.writerows(type_rows)
    with open(os.path.join(OUTPUT, "exp2_confusion.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["actual"] + breaker.TYPES)
        for g in breaker.TYPES:
            w.writerow([g] + [confusion[g][t] for t in breaker.TYPES])
    with open(os.path.join(OUTPUT, "exp2_breaking.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(break_rows[0])); w.writeheader(); w.writerows(break_rows)

    # 3) Feature importances
    clf = breaker.classifier()
    for name, v in sorted(zip(breaker.FEATURE_NAMES, clf.feature_importances_), key=lambda kv: -kv[1]):
        print(f"feature importance {name:24} {v:.3f}")


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    os.makedirs(OUTPUT, exist_ok=True)
    main()
