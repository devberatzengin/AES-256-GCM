"""Experiment: how breaking success with frequency analysis varies by text length and
language table.

Each trial: a random window is taken from the source text (Turkish / English, non-repeating),
encrypted with a random key, and broken without knowing the key. Success = the key is found
exactly. Output: experiment_results.csv
"""
import csv
import os
import random

import classic
from benchmark import UZUN_EN, UZUN_TR
OUTPUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output")

TRIALS = 200
SEED = 2026  # fixed for reproducibility


def window(text, n, rnd):
    t = classic.clean(text)
    b = rnd.randrange(0, len(t) - n + 1)
    return t[b:b + n]


def main():
    rnd = random.Random(SEED)
    sources = {"tr": UZUN_TR, "en": UZUN_EN}
    rows = []

    # Caesar: length x text language x frequency table
    for n in [10, 20, 30, 50, 100, 200]:
        for text_lang, src in sources.items():
            trials = [(window(src, n, rnd), rnd.randrange(1, 26)) for _ in range(TRIALS)]
            for table in ["tr", "en", "auto"]:
                success = sum(classic.caesar_break(classic.caesar_encrypt(m, k), table)[0] == k for m, k in trials)
                rows.append({"cipher": "caesar", "text_lang": text_lang, "table": table,
                             "length": n, "success_rate": success / TRIALS})

    # Vigenere: random 5-letter key, length x text language (auto table)
    for n in [50, 100, 200, 400, 800]:
        for text_lang, src in sources.items():
            success = 0
            for _ in range(TRIALS):
                m = window(src, n, rnd)
                k = "".join(rnd.choice(classic.ALPHABET) for _ in range(5))
                success += classic.vigenere_break(classic.vigenere_encrypt(m, k))[0] == k
            rows.append({"cipher": "vigenere", "text_lang": text_lang, "table": "auto",
                         "length": n, "success_rate": success / TRIALS})

    with open(os.path.join(OUTPUT, "experiment_results.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for s in rows:
        print(f"{s['cipher']:9} text={s['text_lang']} table={s['table']:8} n={s['length']:4} "
              f"success={s['success_rate']:.1%}")


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    os.makedirs(OUTPUT, exist_ok=True)
    main()
