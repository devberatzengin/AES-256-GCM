"""Cipher-type features (v2): the original 8 statistics, generalised to any alphabet, plus
Beaufort / Autokey / Playfair discriminators and Turkish morphology signals.

Groups (used for the feature-group ablation in E1):
  ioc      : IoC, periodic IoC gain, autokey chain IoC
  chi      : raw / sorted / best-Caesar / Beaufort-vs-Vigenère chi-square
  lm       : n-gram LM score, letter entropy, vowel ratio
  playfair : even length, doubled-letter digraph rate, absent letters
  morph    : vowel-harmony break, rounding-harmony break, suffix rate, consonant clusters
"""
from __future__ import annotations

import numpy as np

import alphabet as alph
import morphology
import ngram

FEATURE_NAMES = [
    "IoC", "periyodik IoC artışı", "autokey zincir IoC",
    "ki-kare (ham)", "ki-kare (sıralı)", "en iyi Sezar ki-karesi", "Beaufort−Vigenère ki-kare farkı",
    "5-gram skoru", "harf entropisi", "ünlü oranı",
    "çift uzunluk", "aynı harfli digraf oranı", "hiç geçmeyen harf oranı",
    "ünlü uyumu kırılması", "küçük ünlü uyumu kırılması", "ek sıklığı", "3'lü ünsüz kümesi",
]
GROUPS = {
    "ioc": [0, 1, 2],
    "chi": [3, 4, 5, 6],
    "lm": [7, 8, 9],
    "playfair": [10, 11, 12],
    "morph": [13, 14, 15, 16],
}
LEGACY = [0, 1, 3, 4, 5, 7, 8, 9]  # the 8 features of the original system


def ioc(x, m):
    n = len(x)
    if n < 2:
        return 0.0
    c = np.bincount(x, minlength=m)
    return float((c * (c - 1)).sum() / (n * (n - 1)))


def _chi(counts, expected):
    return float(((counts - expected) ** 2 / np.maximum(expected, 1e-9)).sum())


def _best_shift_chi(col, p, m, reverse=False):
    n = len(col)
    if n == 0:
        return 0.0
    c = np.bincount(col, minlength=m).astype(float)
    best = np.inf
    for k in range(m):
        # plaintext letter of each cipher letter under shift k
        idx = (k - np.arange(m)) % m if reverse else (np.arange(m) - k) % m
        pc = np.zeros(m)
        np.add.at(pc, idx, c)
        best = min(best, _chi(pc, n * p))
    return best / n


def _autokey_chain_ioc(x, m, max_len=10):
    """Zero-primer autokey decryption makes every column a sequence of plaintext letters shifted
    alternately by +k / -k; splitting by parity gives two Caesar streams with language-like IoC."""
    n = len(x)
    best = 0.0
    for L in range(1, min(max_len, max(1, n // 8)) + 1):
        vals = []
        for r in range(L):
            c = x[r::L]
            p = np.empty(len(c), dtype=np.int64)
            acc = 0
            for j, v in enumerate(c):
                acc = (v - acc) % m
                p[j] = acc
            for par in (0, 1):
                s = p[par::2]
                if len(s) >= 4:
                    vals.append(ioc(s, m))
        if vals:
            best = max(best, float(np.mean(vals)))
    return best


def features(x, a: alph.Alphabet, lm=None) -> list[float]:
    x = np.asarray(x, dtype=np.int64)
    m, n = a.m, len(x)
    lm = lm or ngram.model(a.name, 5)
    p = lm.letter_prob
    counts = np.bincount(x, minlength=m).astype(float)
    i0 = ioc(x, m)
    max_len = max(2, min(10, n // 15))
    col_iocs = {L: np.mean([ioc(x[r::L], m) for r in range(L)]) for L in range(2, max_len + 1)}
    bestL = max(col_iocs, key=col_iocs.get)
    periodic = col_iocs[bestL] - i0
    chi_raw = _chi(counts, n * p) / n
    chi_sorted = _chi(np.sort(counts)[::-1], n * np.sort(p)[::-1]) / n
    chi_caesar = _best_shift_chi(x, p, m)
    L = bestL if periodic > 0.005 else 1
    fw = np.mean([_best_shift_chi(x[r::L], p, m) for r in range(L)])
    bw = np.mean([_best_shift_chi(x[r::L], p, m, reverse=True) for r in range(L)])
    freq = counts[counts > 0] / n
    entropy = float(-(freq * np.log2(freq)).sum())
    vow = morphology.sets(a)[0]
    vowel = float(vow[x].mean()) if n else 0.0
    even = float(n % 2 == 0)
    pairs = x[: n - n % 2].reshape(-1, 2) if n >= 2 else np.zeros((0, 2), dtype=np.int64)
    dbl = float((pairs[:, 0] == pairs[:, 1]).mean()) if len(pairs) else 0.0
    absent = float((counts == 0).sum() / m)
    return [i0, periodic, _autokey_chain_ioc(x, m),
            chi_raw, chi_sorted, chi_caesar, fw - bw,
            lm.score(x), entropy, vowel,
            even, dbl, absent] + morphology.features(x, a)


def matrix(seqs, a: alph.Alphabet, cols=None) -> np.ndarray:
    lm = ngram.model(a.name, 5)
    X = np.array([features(s, a, lm) for s in seqs], dtype=np.float64)
    return X if cols is None else X[:, cols]
