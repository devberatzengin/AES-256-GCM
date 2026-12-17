"""Position-level confidence of a breaker's plaintext (which letters the statistics are unsure of).

  periodic (Vigenère / Beaufort / Autokey): per key column, the LM margin between the chosen key
      value and the best alternative; all positions of a column share it. Alternatives = the
      letters the runner-up key values would produce.
  substitution: per cipher letter, the margin of the best alternative swap of its plain letter,
      scaled down for rare letters (few occurrences = little evidence). Alternatives = the plain
      letters of the best swaps.
  other types: the n-gram log-probability of the letter in its context relative to the text.
Returns conf (0..1 per position, low = suspicious) and alts {position: [letters]}.
"""
from __future__ import annotations

import numpy as np

import ciphers


def _squash(margins: np.ndarray) -> np.ndarray:
    # margins are LM score differences per letter; map to 0..1 (0.5 at the median)
    if len(margins) == 0:
        return margins
    med = np.median(margins) + 1e-9
    return 1 - np.exp(-np.maximum(margins, 0) / med * 0.7)


def periodic(c, ctype, key, sc):
    m, n = sc.a.m, len(c)
    key = np.asarray(key, dtype=np.int64)
    L = len(key)
    base = ciphers.decrypt(c, ctype, key, m)
    s0 = sc.fast(base)
    margins, alts = np.zeros(n), {}
    for col in range(L):
        scores = []
        for k in range(m):
            if k == key[col]:
                continue
            kk = key.copy()
            kk[col] = k
            scores.append((sc.fast(ciphers.decrypt(c, ctype, kk, m)), k))
        scores.sort(reverse=True)
        margin = (s0 - scores[0][0]) * n / max(1, len(range(col, n, L)))
        margins[col::L] = margin
        alt_keys = [k for _, k in scores[:2]]
        for k in alt_keys:
            kk = key.copy()
            kk[col] = k
            p = ciphers.decrypt(c, ctype, kk, m)
            for i in range(col, n, L):
                alts.setdefault(i, [])
                if p[i] != base[i] and p[i] not in alts[i]:
                    alts[i].append(int(p[i]))
    return _squash(margins), alts


def substitution(c, dec_table, sc):
    m, n = sc.a.m, len(c)
    d = np.asarray(dec_table, dtype=np.int64).copy()
    s0 = sc.fast(d[c])
    counts = np.bincount(c, minlength=m)
    conf_letter, alts_letter = {}, {}
    for a in np.unique(c):
        best = []
        for b in range(m):
            if b == a:
                continue
            d[a], d[b] = d[b], d[a]
            best.append((sc.fast(d[c]), int(d[a])))
            d[a], d[b] = d[b], d[a]
        best.sort(reverse=True)
        margin = (s0 - best[0][0]) * n / max(1, counts[a])
        conf_letter[int(a)] = margin * min(1.0, counts[a] / 4)  # rare letters: little evidence
        alts_letter[int(a)] = [p for _, p in best[:2]]
    margins = np.array([conf_letter[int(v)] for v in c])
    conf = _squash(margins)
    alts = {i: alts_letter[int(v)] for i, v in enumerate(c)}
    return conf, alts


def lm_local(plain, sc):
    lp = sc.lm.position_logprobs(np.asarray(plain, dtype=np.int64))
    # smooth over a 3-letter window: an unlikely letter also lowers its neighbours' terms
    k = np.convolve(lp, np.ones(3) / 3, mode="same")
    z = (k - k.mean()) / (k.std() + 1e-9)
    return 1 / (1 + np.exp(-1.5 * (z + 0.5))), {}


def position_confidence(c, ctype, sol, sc):
    c = np.asarray(c, dtype=np.int64)
    if ctype in ciphers.POLY and sol.key is not None:
        conf, alts = periodic(c, ctype, sol.key, sc)
    elif ctype == "substitution" and "decrypt_table" in sol.extra:
        conf, alts = substitution(c, sol.extra["decrypt_table"], sc)
    else:
        conf, alts = lm_local(sol.plain, sc)
    return np.asarray(conf, dtype=float), alts


def suspicious(conf, share: float = 0.25, cap: float = 0.5) -> np.ndarray:
    """Positions to mark: the least confident `share` of letters, but only those below `cap`."""
    if len(conf) == 0:
        return np.zeros(0, bool)
    thr = min(np.quantile(conf, share), cap)
    return conf <= thr
