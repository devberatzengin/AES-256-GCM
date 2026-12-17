"""Turn an LLM repair back into a KEY and measure how well ONE key explains it.

Unified consistency (all cipher types):
    T(r) = max over keys K of  agreement(decrypt(c, K), r)
i.e. the share of repaired letters that a single key of the cipher can produce. A genuine repair
of a partly correct decryption is explained by the true key (T close to 1, except for the letters
the LLM got wrong); a fluent but invented ("hallucinated") text is not (T low), because the key
space cannot reproduce arbitrary letters.

Per type the maximising key is found exactly or by search:
  caesar / affine        exhaustive over the key space (affine candidates also solved from two
                          reliable letter pairs by the congruence  c1-c2 = a(r1-r2) mod m)
  vigenere / beaufort    each position implies one key value (c-r or c+r); per period L the
  autokey                column majority is the key; autokey uses the chain identity
                          p_j = B_j + S_j * primer (see solver._column_decrypt)
  substitution           one-to-one majority mapping (votes), see _substitution
  transposition          exhaustive column orders for L <= 7, hill climbing above
  playfair               digraph votes locked as constraints, square found by annealing
Returns KeyFit(key, T, locks) where `locks` are the parts supported strongly enough to be fixed
while the breaker searches the rest again.
"""
from __future__ import annotations

import itertools
import math
from collections import Counter
from dataclasses import dataclass, field

import numpy as np

import ciphers
import solver

MIN_LOCK_SUPPORT = 2
LOCK_SHARE = 0.75


@dataclass
class KeyFit:
    ctype: str
    key: object
    T: float
    period: int | None = None
    locks: dict = field(default_factory=dict)


def agreement(a, b) -> float:
    a, b = np.asarray(a), np.asarray(b)
    if len(b) == 0 or len(a) != len(b):
        return 0.0
    return float((a == b).mean())


def _caesar(c, r, m):
    k = Counter(((c - r) % m).tolist()).most_common(1)[0][0]
    return KeyFit("caesar", k, agreement(ciphers.caesar(c, k, m, True), r))


def _affine(c, r, m):
    cands = set()
    pairs = [p for p, _ in Counter(zip(c.tolist(), r.tolist())).most_common(6)]
    for (c1, r1), (c2, r2) in itertools.combinations(pairs, 2):
        d = (r1 - r2) % m
        if math.gcd(d, m) == 1:
            a = ((c1 - c2) * pow(d, -1, m)) % m
            if math.gcd(a, m) == 1:
                cands.add((a, (c1 - a * r1) % m))
    best = None
    for a in ciphers.affine_multipliers(m):  # exhaustive check (exact maximum)
        for b in range(m):
            t = agreement(ciphers.affine(c, (a, b), m, True), r)
            if best is None or t > best[1]:
                best = ((a, b), t)
    return KeyFit("affine", best[0], best[1], locks={"congruence_candidates": len(cands)})


def implied_keys(ctype, c, r, L, m):
    """Key value implied by every position for period L (column index = position mod L)."""
    if ctype == "vigenere":
        return (c - r) % m
    if ctype == "beaufort":
        return (c + r) % m
    # autokey: p_j = B_j + S_j * k  ->  k = S_j * (p_j - B_j)
    out = np.empty(len(c), dtype=np.int64)
    for col in range(L):
        cc = c[col::L]
        acc, sg = 0, -1
        ks = []
        for j, v in enumerate(cc):
            acc = v - acc
            ks.append((sg * (r[col + j * L] - acc)) % m)
            sg = -sg
        out[col::L] = ks
    return out


def _periodic(ctype, c, r, m, max_len=12):
    n = len(c)
    fits = []
    for L in range(1, max(1, min(max_len, n // 4)) + 1):
        imp = implied_keys(ctype, c, r, L, m)
        key, agree, locks = [], 0, {}
        for col in range(L):
            cnt = Counter(imp[col::L].tolist())
            k, v = cnt.most_common(1)[0]
            key.append(k)
            agree += v
            if v >= MIN_LOCK_SUPPORT and v / sum(cnt.values()) >= LOCK_SHARE:
                locks[col] = k
        fits.append((agree / n, L, np.array(key, dtype=np.int64), locks))
    best_t = max(f[0] for f in fits)
    t, L, key, locks = min((f for f in fits if f[0] >= best_t - 0.03), key=lambda f: f[1])
    return KeyFit(ctype, key, t, period=L, locks=locks)


def _substitution(c, r, m):
    votes = {}
    for a, b in zip(c.tolist(), r.tolist()):
        votes.setdefault(a, Counter())[b] += 1
    chosen = {}
    for a, cnt in votes.items():
        b, k = cnt.most_common(1)[0]
        if k >= MIN_LOCK_SUPPORT and k / sum(cnt.values()) >= LOCK_SHARE:
            chosen[a] = (b, k)
    by_plain = {}
    for a, (b, k) in chosen.items():
        if b not in by_plain or k > chosen[by_plain[b]][1]:
            by_plain[b] = a
    fixed = {a: b for b, a in by_plain.items()}
    # best one-to-one explanation: greedy assignment by vote count
    pairs = sorted(((k, a, b) for a, cnt in votes.items() for b, k in cnt.items()), reverse=True)
    used_a, used_b, mapping = set(), set(), {}
    for k, a, b in pairs:
        if a not in used_a and b not in used_b:
            mapping[a] = b
            used_a.add(a)
            used_b.add(b)
    t = sum(1 for a, b in zip(c.tolist(), r.tolist()) if mapping.get(a) == b) / len(c)
    return KeyFit("substitution", mapping, t, locks=fixed)


def _transposition(c, r, max_cols=9, restarts=4):
    n = len(c)
    best = None
    for L in range(2, min(max_cols, max(2, n // 4)) + 1):
        if L <= 7:
            for perm in itertools.permutations(range(L)):
                t = agreement(ciphers.transposition(c, list(perm), decrypt=True), r)
                if best is None or t > best[0] + 1e-12:
                    best = (t, list(perm), L)
        else:
            rnd = np.random.default_rng(L)
            for _ in range(restarts):
                key = list(rnd.permutation(L))
                t = agreement(ciphers.transposition(c, key, decrypt=True), r)
                improved = True
                while improved:
                    improved = False
                    for i in range(L):
                        for j in range(i + 1, L):
                            key[i], key[j] = key[j], key[i]
                            t2 = agreement(ciphers.transposition(c, key, decrypt=True), r)
                            if t2 > t:
                                t, improved = t2, True
                            else:
                                key[i], key[j] = key[j], key[i]
                if best is None or t > best[0] + 1e-12:
                    best = (t, key[:], L)
    return KeyFit("transposition", best[1], best[0], period=best[2], locks={"order": best[1]})


def _playfair(c, r, sc):
    c = c[: len(c) - len(c) % 2]
    r = r[: len(c)]
    votes = {}
    for i in range(0, len(c) - 1, 2):
        votes.setdefault((int(c[i]), int(c[i + 1])), Counter())[(int(r[i]), int(r[i + 1]))] += 1
    locks = {}
    for cp, cnt in votes.items():
        pp, k = cnt.most_common(1)[0]
        if k >= MIN_LOCK_SUPPORT and k / sum(cnt.values()) >= LOCK_SHARE:
            locks[cp] = pp
    # a square that satisfies the votes: anneal on agreement with r (+ LM as tie-breaker)
    sol = solver.playfair_break(c, _AgreementScorer(sc, r), digraphs=locks, restarts=6, steps=4000)
    sq = np.array([ord(ch) - 65 for ch in sol.key], dtype=np.int64)
    t = agreement(solver.playfair_decrypt_fast(c, sq), r)
    return KeyFit("playfair", sol.key, t, locks=locks)


class _AgreementScorer:
    """Scorer stand-in whose 'fast' score is agreement with the repaired text (plus a little LM)."""

    def __init__(self, sc, r):
        self.sc, self.r, self.a = sc, np.asarray(r), sc.a
        self.letter_prob = sc.letter_prob
        self.use_dict = self.use_morph = False

    def fast(self, x):
        k = min(len(x), len(self.r))
        return float((x[:k] == self.r[:k]).mean()) + 0.02 * self.sc.fast(x)

    full = fast


def fit(ctype: str, c, r, sc) -> KeyFit:
    """Key that best explains the repaired text r for ciphertext c (both int arrays)."""
    c, r = np.asarray(c, dtype=np.int64), np.asarray(r, dtype=np.int64)
    m = sc.a.m
    if ctype == "caesar":
        return _caesar(c, r, m)
    if ctype == "affine":
        return _affine(c, r, m)
    if ctype in ciphers.POLY:
        return _periodic(ctype, c, r, m, 10 if ctype == "autokey" else 12)
    if ctype == "substitution":
        return _substitution(c, r, m)
    if ctype == "transposition":
        return _transposition(c, r)
    if ctype == "playfair":
        return _playfair(c, r, sc)
    raise ValueError(ctype)


def apply(ctype: str, c, kf: KeyFit, sc):
    """Plaintext after accepting a key fit: locked parts fixed, the breaker searches the rest.
    Returns (plain, key)."""
    c = np.asarray(c, dtype=np.int64)
    m = sc.a.m
    if ctype in ("caesar", "affine"):
        return ciphers.decrypt(c, ctype, kf.key, m), kf.key
    if ctype in ciphers.POLY:
        free = [i for i in range(kf.period) if i not in kf.locks]
        if not free:
            return ciphers.decrypt(c, ctype, kf.key, m), kf.key
        s = solver.break_as(c, ctype, sc, fixed_cols=kf.locks, lengths=[kf.period])
        # columns without a lock start from the fitted key if that scores better
        direct = ciphers.decrypt(c, ctype, kf.key, m)
        if sc.full(direct) >= s.score:
            return direct, kf.key
        return s.plain, s.key
    if ctype == "substitution":
        s = solver.break_as(c, "substitution", sc, fixed=kf.locks)
        return s.plain, s.key
    if ctype == "transposition":
        return ciphers.transposition(c, kf.key, decrypt=True), kf.key
    if ctype == "playfair":
        sq = np.array([ord(ch) - 65 for ch in kf.key], dtype=np.int64)
        cc = c[: len(c) - len(c) % 2]
        return solver.playfair_decrypt_fast(cc, sq), kf.key
    raise ValueError(ctype)
