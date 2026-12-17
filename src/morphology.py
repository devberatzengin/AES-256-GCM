"""Turkish morphological signals for space-less text (vowel harmony, suffixes, syllables).

Turkish is agglutinative and obeys vowel harmony: inside a word, consecutive vowels agree in
frontness (büyük ünlü uyumu: a ı o u / e i ö ü) and, for high vowels, in rounding (küçük ünlü
uyumu). An n-gram model sees only 3-5 letters; these signals look at a whole word span.

Decrypted text has no spaces, so the signals are computed over the vowel sequence:
  harmony_break   : share of consecutive vowel pairs that switch front/back class. Natural text
                    switches only at (some) word boundaries; random / wrong text ~50%.
                    TR29 uses all 8 vowels; TR26 can only tell A (back) from E (front) because
                    ı/i, o/ö, u/ü were folded together - this is the information folding destroys.
  rounding_break  : (TR29) share of high vowels (ı i u ü) after a rounded vowel that are unrounded
                    plus high vowels after an unrounded vowel that are rounded (small harmony).
  suffix_rate     : frequent suffix strings (-LAR/-LER, -NIN, -YOR, -DA/-DE, -MIŞ, -DIR, ...) per
                    100 letters.
  cluster_rate    : share of positions starting a 3-consonant cluster (rare in Turkish).
With word boundaries (lexicon segmentation) word_harmony() checks harmony per word.
"""
from __future__ import annotations

import re

import numpy as np

import alphabet as alph

SUFFIXES = {
    "TR29": ["LAR", "LER", "NIN", "NİN", "NUN", "NÜN", "YOR", "DIR", "DİR", "DUR", "DÜR", "TIR", "TİR",
             "MIŞ", "MİŞ", "MUŞ", "MÜŞ", "LIK", "LİK", "LUK", "LÜK", "SIZ", "SİZ", "DAN", "DEN", "TAN",
             "TEN", "INDA", "İNDE", "ACAK", "ECEK", "MAK", "MEK", "LARI", "LERİ"],
    "TR26": ["LAR", "LER", "NIN", "NUN", "YOR", "DIR", "DUR", "TIR", "MIS", "MUS", "LIK", "LUK",
             "SIZ", "DAN", "DEN", "TAN", "TEN", "INDA", "INDE", "ACAK", "ECEK", "MAK", "MEK", "LARI", "LERI"],
}
FEATURE_NAMES = ["ünlü uyumu kırılması", "küçük ünlü uyumu kırılması", "ek sıklığı", "3'lü ünsüz kümesi"]


def _sets(a: alph.Alphabet):
    vow = np.zeros(a.m, bool)
    front = np.zeros(a.m, bool)
    back = np.zeros(a.m, bool)
    rnd = np.zeros(a.m, bool)
    for c, i in a.index.items():
        vow[i] = c in a.vowels
        front[i] = c in a.front
        back[i] = c in a.back
        rnd[i] = c in a.rounded
    return vow, front, back, rnd


_SETS = {}


def sets(a: alph.Alphabet):
    if a.name not in _SETS:
        _SETS[a.name] = _sets(a)
    return _SETS[a.name]


def harmony_break(x: np.ndarray, a: alph.Alphabet) -> float:
    """Share of consecutive classified vowels that switch front/back class."""
    _, front, back, _ = sets(a)
    x = np.asarray(x, dtype=np.int64)
    cls = np.where(front[x], 1, np.where(back[x], 0, -1))
    cls = cls[cls >= 0]
    if len(cls) < 3:
        return 0.5
    return float(np.mean(cls[1:] != cls[:-1]))


def rounding_break(x: np.ndarray, a: alph.Alphabet) -> float:
    """Small harmony: a high vowel should be rounded iff the previous vowel is rounded (TR29)."""
    if a.name != "TR29":
        return 0.5
    vow, _, _, rnd = sets(a)
    high = np.zeros(a.m, bool)
    for c in "IİUÜ":
        high[a.index[c]] = True
    x = np.asarray(x, dtype=np.int64)
    v = x[vow[x]]
    if len(v) < 3:
        return 0.5
    prev, cur = v[:-1], v[1:]
    mask = high[cur]
    if mask.sum() == 0:
        return 0.5
    return float(np.mean(rnd[prev[mask]] != rnd[cur[mask]]))


def suffix_rate(text: str, a: alph.Alphabet) -> float:
    n = max(1, len(text))
    return 100.0 * sum(text.count(s) for s in SUFFIXES[a.name]) / n


def cluster_rate(x: np.ndarray, a: alph.Alphabet) -> float:
    vow = sets(a)[0]
    x = np.asarray(x, dtype=np.int64)
    if len(x) < 3:
        return 0.0
    c = ~vow[x]
    return float(np.mean(c[:-2] & c[1:-1] & c[2:]))


def features(x: np.ndarray, a: alph.Alphabet) -> list[float]:
    x = np.asarray(x, dtype=np.int64)
    t = a.to_text(x)
    return [harmony_break(x, a), rounding_break(x, a), suffix_rate(t, a), cluster_rate(x, a)]


def morph_score(x: np.ndarray, a: alph.Alphabet) -> float:
    """Higher = more Turkish-like. Combines harmony, suffix and cluster signals (0..~1 scale)."""
    x = np.asarray(x, dtype=np.int64)
    hb = harmony_break(x, a)
    rb = rounding_break(x, a) if a.name == "TR29" else 0.5
    sr = min(suffix_rate(a.to_text(x), a), 6.0) / 6.0
    cr = cluster_rate(x, a)
    return float((0.5 - hb) + 0.5 * (0.5 - rb) + 0.3 * sr - cr)


def word_harmony(words: list[str], a: alph.Alphabet) -> float:
    """Share of multi-vowel words that obey major vowel harmony (front/back) completely."""
    _, front, back, _ = sets(a)
    ok = tot = 0
    for w in words:
        x = a.to_numbers(w, cleaned=True)
        cls = [1 if front[v] else 0 for v in x if front[v] or back[v]]
        if len(cls) >= 2:
            tot += 1
            ok += len(set(cls)) == 1
    return ok / tot if tot else 0.0


def natural_violation_rate(raw_text: str, a: alph.Alphabet) -> float:
    """Major harmony violation rate of the words of a natural text (corpus statistic for E5)."""
    words = [w for w in re.split(r"\s+", raw_text) if w]
    return 1.0 - word_harmony([a.clean(w) for w in words], a)
