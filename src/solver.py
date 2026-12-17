"""v2 keyless breakers for all cipher types, alphabet-aware, with a pluggable Scorer.

Every breaker returns a Solution(plain, key, score) for an integer ciphertext. Searches use the
scorer's fast LM score; final candidates are reranked with the full score (LM + dictionary +
morphology) when the scorer has them. Model selection between key lengths / column counts uses a
description-length penalty: score - log2|K| / n (a longer key must buy its extra parameters).

Constraints used by the LLM repair loop (repair/loop.py):
  fixed      substitution  {cipher index: plain index} locked mappings
  fixed_cols vigenere/beaufort/autokey  {column: key value}
  digraphs   playfair      {cipher pair: plain pair} that a square must satisfy
Crib (known plaintext word, position unknown): supported for vigenere, beaufort, substitution, caesar,
affine (key filtering) and transposition (window must contain the crib).
"""
from __future__ import annotations

import itertools
import math
import random
from dataclasses import dataclass, field

import numpy as np

import ciphers
import scoring


@dataclass
class Solution:
    ctype: str
    plain: np.ndarray
    key: object
    score: float
    extra: dict = field(default_factory=dict)


def _penalty(bits: float, n: int) -> float:
    return bits * math.log(2) / max(1, n)


def _crib_hits(x: np.ndarray, crib: np.ndarray | None) -> bool:
    if crib is None or len(crib) == 0:
        return True
    k = len(crib)
    if len(x) < k:
        return False
    w = np.lib.stride_tricks.sliding_window_view(x, k)
    return bool((w == crib).all(axis=1).any())


def _best_full(cands, sc: scoring.Scorer, crib=None, top: int = 5):
    """cands: list of (fast score, plain, key, penalty). Rerank the top ones with the full score."""
    cands = sorted(cands, key=lambda c: -(c[0] - c[3]))[:top]
    best = None
    for fast, plain, key, pen in cands:
        s = sc.full(plain) - pen + (0.0 if _crib_hits(plain, crib) else -5.0)
        if best is None or s > best[0]:
            best = (s, plain, key)
    return best


# ---------------------------------------------------------------- Caesar / affine

def caesar_break(x, sc, crib=None):
    m = sc.a.m
    cands = [(sc.fast(p), p, k, 0.0) for k in range(m) for p in [ciphers.caesar(x, k, m, True)]]
    s, p, k = _best_full(cands, sc, crib)
    return Solution("caesar", p, k, s)


def affine_break(x, sc, crib=None):
    m = sc.a.m
    cands = []
    for a in ciphers.affine_multipliers(m):
        for b in range(m):
            p = ciphers.affine(x, (a, b), m, True)
            cands.append((sc.fast(p), p, (a, b), 0.0))
    s, p, k = _best_full(cands, sc, crib, top=8)
    return Solution("affine", p, k, s)


# ---------------------------------------------------------------- periodic (Vigenère, Beaufort, Autokey)

def _column_decrypt(ctype, x, L, m):
    """Returns f(col, kval) -> (positions, plain letters of that column) as fast vector ops."""
    n = len(x)
    if ctype == "vigenere":
        return lambda r, k: (np.arange(r, n, L), (x[r::L] - k) % m)
    if ctype == "beaufort":
        return lambda r, k: (np.arange(r, n, L), (k - x[r::L]) % m)
    # autokey: column chain p_j = c_j - p_{j-1}, p_{-1} = primer  =>  p = B + S*k
    base, sign = {}, {}
    for r in range(L):
        c = x[r::L]
        b = np.empty(len(c), dtype=np.int64)
        s = np.empty(len(c), dtype=np.int64)
        acc, sg = 0, -1
        for j, v in enumerate(c):
            acc = v - acc
            b[j] = acc
            s[j] = sg
            sg = -sg
        base[r], sign[r] = b, s
    return lambda r, k: (np.arange(r, n, L), (base[r] + sign[r] * k) % m)


def periodic_break(x, sc, ctype="vigenere", max_len=20, fixed_cols=None, crib=None, passes=2, pair_moves=True,
                   lengths=None):
    """Column-wise key search: chi-square start, then coordinate ascent on the LM score."""
    m, n = sc.a.m, len(x)
    lp = np.log(np.maximum(sc.letter_prob, 1e-12))
    upper = max(1, min(max_len, n // 3))
    lengths = lengths or range(1, upper + 1)
    cands = []
    for L in lengths:
        col = _column_decrypt(ctype, x, L, m)
        key = np.zeros(L, dtype=np.int64)
        for r in range(L):  # unigram start
            key[r] = max(range(m), key=lambda k: lp[col(r, k)[1]].sum())
        for r, v in (fixed_cols or {}).items():
            if r < L:
                key[r] = v
        plain = np.empty(n, dtype=np.int64)

        def build():
            for r in range(L):
                pos, val = col(r, key[r])
                plain[pos] = val
            return plain.copy()

        cur = build()
        # coarse stage (smooth search LM), then fine stage (full-order LM) from the coarse key
        for f, npass in ((_search_fn(sc), passes + 1), (sc.fast, passes)):
            best_s = f(cur)
            for _ in range(npass):
                improved = False
                for r in range(L):
                    if fixed_cols and r in fixed_cols:
                        continue
                    pos, _ = col(r, 0)
                    keep = key[r]
                    for k in range(m):
                        if k == keep:
                            continue
                        cur[pos] = col(r, k)[1]
                        s = f(cur)
                        if s > best_s + 1e-12:
                            best_s, key[r], improved = s, k, True
                    cur[pos] = col(r, key[r])[1]
                if not improved and (f is sc.fast or L < 2 or not pair_moves):
                    break
                if f is not sc.fast and L >= 2 and pair_moves:
                    # joint moves on adjacent column pairs: with few letters per column a single
                    # column change cannot climb out when its neighbour is also wrong
                    for r in range(L):
                        r2 = (r + 1) % L
                        if fixed_cols and (r in fixed_cols or r2 in fixed_cols):
                            continue
                        pos1, _ = col(r, 0)
                        pos2, _ = col(r2, 0)
                        k1, k2 = key[r], key[r2]
                        for a_ in range(m):
                            cur[pos1] = col(r, a_)[1]
                            for b_ in range(m):
                                cur[pos2] = col(r2, b_)[1]
                                s = f(cur)
                                if s > best_s + 1e-12:
                                    best_s, k1, k2, improved = s, a_, b_, True
                        key[r], key[r2] = k1, k2
                        cur[pos1] = col(r, k1)[1]
                        cur[pos2] = col(r2, k2)[1]
                    if not improved:
                        break
        cands.append((best_s, cur.copy(), key.copy(), _penalty(L * math.log2(m), n)))
    s, p, k = _best_full(cands, sc, crib, top=4)
    if ctype in ("vigenere", "beaufort"):
        k = _shortest_period(k)
    return Solution(ctype, p, k, s)


def _shortest_period(k: np.ndarray) -> np.ndarray:
    L = len(k)
    for p in range(1, L + 1):
        if L % p == 0 and np.array_equal(np.resize(k[:p], L), k):
            return k[:p].copy()
    return k


def periodic_crib_break(x, sc, ctype, crib, max_len=20, top=8):
    """Known-plaintext (crib) attack, crib position unknown: every placement p and period L implies
    key values for the columns the crib covers (must agree when the crib is longer than L); the
    other columns start from their unigram best. The `top` placements by LM score are completed by
    the normal column search with the implied columns locked."""
    m, n, k = sc.a.m, len(x), len(crib)
    lp = np.log(np.maximum(sc.letter_prob, 1e-12))
    scored = []
    for L in range(1, max(1, min(max_len, n // 3)) + 1):
        col = _column_decrypt(ctype, x, L, m)
        free_best = [max(range(m), key=lambda kv: lp[col(r, kv)[1]].sum()) for r in range(L)]
        for p in range(0, n - k + 1):
            fixed, ok = {}, True
            for j in range(k):
                r = (p + j) % L
                # key value that maps cipher position p+j to crib[j] in column r
                cand = [kv for kv in range(m) if col(r, kv)[1][(p + j) // L] == crib[j]]
                if not cand or fixed.get(r, cand[0]) != cand[0]:
                    ok = False
                    break
                fixed[r] = cand[0]
            if not ok:
                continue
            key = np.array([fixed.get(r, free_best[r]) for r in range(L)], dtype=np.int64)
            plain = ciphers.decrypt(x, ctype, key, m) if ctype != "autokey" else None
            if plain is None:
                plain = np.empty(n, dtype=np.int64)
                for r in range(L):
                    pos, val = col(r, key[r])
                    plain[pos] = val
            scored.append((_search_fn(sc)(plain) - _penalty(L * math.log2(m), n), L, fixed))
    scored.sort(key=lambda z: -z[0])
    cands = []
    for _, L, fixed in scored[:top]:
        s = periodic_break(x, sc, ctype, fixed_cols=fixed, lengths=[L], pair_moves=False)
        cands.append((s.score, s.plain, s.key, 0.0))
    if not cands:
        return periodic_break(x, sc, ctype, max_len=max_len)
    s, p, kk = _best_full(cands, sc, crib, top=len(cands))
    return Solution(ctype, p, kk, s, {"crib": True})


def vigenere_break(x, sc, crib=None, **kw):
    if crib is not None and len(crib) and "fixed_cols" not in kw:
        return periodic_crib_break(x, sc, "vigenere", crib)
    return periodic_break(x, sc, "vigenere", crib=crib, **kw)


def beaufort_break(x, sc, crib=None, **kw):
    if crib is not None and len(crib) and "fixed_cols" not in kw:
        return periodic_crib_break(x, sc, "beaufort", crib)
    return periodic_break(x, sc, "beaufort", crib=crib, **kw)


def autokey_break(x, sc, crib=None, **kw):
    kw.setdefault("max_len", 10)
    if crib is not None and len(crib) and "fixed_cols" not in kw:
        return periodic_crib_break(x, sc, "autokey", crib, max_len=kw["max_len"])
    return periodic_break(x, sc, "autokey", crib=crib, **kw)


# ---------------------------------------------------------------- substitution (simulated annealing)

def substitution_break(x, sc, crib=None, fixed=None, restarts=8, steps=4000, start_T=2.0, seed=1):
    """Search the DECRYPTION table d (cipher letter -> plain letter) by simulated annealing on
    pair swaps. fixed: {cipher: plain} locked mappings (repair loop / crib)."""
    m, n = sc.a.m, len(x)
    rnd = random.Random(seed)
    counts = np.bincount(x, minlength=m)
    fixed = dict(fixed or {})
    if crib is not None and len(crib) and not fixed:
        fixed = _crib_mapping(x, crib, sc)
    free_c = [int(c) for c in np.argsort(-counts, kind="stable") if int(c) not in fixed]
    free_p = [int(p) for p in np.argsort(-sc.letter_prob, kind="stable") if int(p) not in fixed.values()]
    present = [c for c in free_c if counts[c] > 0]
    finals = []
    for r in range(restarts):
        d = np.zeros(m, dtype=np.int64)
        for c, p in fixed.items():
            d[c] = p
        fp = free_p[:]
        if r:  # perturbed frequency-rank start
            for _ in range(r * 2):
                i, j = rnd.randrange(len(fp)), rnd.randrange(len(fp))
                fp[i], fp[j] = fp[j], fp[i]
        for c, p in zip(free_c, fp):
            d[c] = p
        f = _search_fn(sc)
        cur = f(d[x])
        best_local, best_d = cur, d.copy()
        T = start_T
        decay = (0.01 / start_T) ** (1.0 / steps)
        for _ in range(steps):
            a = present[rnd.randrange(len(present))] if present else 0
            b = free_c[rnd.randrange(len(free_c))]
            if a == b:
                continue
            d[a], d[b] = d[b], d[a]
            s = f(d[x])
            delta = (s - cur) * n
            if delta >= 0 or rnd.random() < math.exp(delta / T):
                cur = s
                if s > best_local:
                    best_local, best_d = s, d.copy()
            else:
                d[a], d[b] = d[b], d[a]
            T *= decay
        best_d = _greedy_swaps(x, best_d, sc.fast, present, free_c)  # fine stage
        finals.append((sc.fast(best_d[x]), best_d[x], best_d.copy(), 0.0))
    s, p, d = _best_full(finals, sc, crib, top=restarts)
    enc_key = np.empty(m, dtype=np.int64)  # encryption key: plain -> cipher
    enc_key[d] = np.arange(m)
    return Solution("substitution", p, enc_key, s, {"decrypt_table": d})


def _search_fn(sc):
    return getattr(sc, "search", sc.fast)


def _greedy_swaps(x, d, f, present, free, max_passes=6):
    """Steepest-ascent over pair swaps of the decryption table with score function f."""
    d = d.copy()
    cur = f(d[x])
    for _ in range(max_passes):
        best = (cur, None)
        for a in present:
            for b in free:
                if a == b:
                    continue
                d[a], d[b] = d[b], d[a]
                s = f(d[x])
                if s > best[0] + 1e-12:
                    best = (s, (a, b))
                d[a], d[b] = d[b], d[a]
        if best[1] is None:
            break
        a, b = best[1]
        d[a], d[b] = d[b], d[a]
        cur = best[0]
    return d


def _crib_mapping(x, crib, sc):
    """Lock the mapping implied by the crib at its most plausible position (consistent one-to-one
    placement whose decryption scores best)."""
    m, k = sc.a.m, len(crib)
    best = None
    for i in range(len(x) - k + 1):
        mp, ok = {}, True
        for c, p in zip(x[i:i + k], crib):
            c, p = int(c), int(p)
            if mp.get(c, p) != p or (p in mp.values() and mp.get(c) != p):
                ok = False
                break
            mp[c] = p
        if not ok:
            continue
        # pattern score: how often the locked letters appear (more evidence = better)
        cover = sum(int((x == c).sum()) for c in mp)
        if best is None or cover > best[0]:
            best = (cover, mp)
    return best[1] if best else {}


# ---------------------------------------------------------------- columnar transposition

def transposition_break(x, sc, crib=None, max_cols=9, restarts=6, seed=3):
    n = len(x)
    rnd = random.Random(seed)
    cands = []
    for L in range(2, min(max_cols, max(2, n // 4)) + 1):
        if L <= 7:
            best = None
            for perm in itertools.permutations(range(L)):
                key = list(perm)
                p = ciphers.transposition(x, key, decrypt=True)
                s = sc.fast(p)
                if best is None or s > best[0]:
                    best = (s, p, key)
        else:  # hill climbing on swaps
            best = None
            for _ in range(restarts):
                key = list(range(L))
                rnd.shuffle(key)
                p = ciphers.transposition(x, key, decrypt=True)
                s = sc.fast(p)
                improved = True
                while improved:
                    improved = False
                    for i in range(L):
                        for j in range(i + 1, L):
                            key[i], key[j] = key[j], key[i]
                            p2 = ciphers.transposition(x, key, decrypt=True)
                            s2 = sc.fast(p2)
                            if s2 > s:
                                s, p, improved = s2, p2, True
                            else:
                                key[i], key[j] = key[j], key[i]
                if best is None or s > best[0]:
                    best = (s, p, key[:])
        cands.append((best[0], best[1], best[2], _penalty(math.lgamma(L + 1) / math.log(2), n)))
    s, p, k = _best_full(cands, sc, crib, top=4)
    return Solution("transposition", p, k, s)


# ---------------------------------------------------------------- Playfair (simulated annealing)

_PF = "ABCDEFGHIKLMNOPQRSTUVWXYZ"
_PF_IDX = np.array([ord(c) - 65 for c in _PF], dtype=np.int64)  # square slot -> TR26 letter


def playfair_decrypt_fast(x: np.ndarray, square: np.ndarray) -> np.ndarray:
    """square: 25 TR26 letter indices row by row (no J). x: even-length ciphertext (TR26)."""
    pos = np.full(26, -1, dtype=np.int64)
    pos[square] = np.arange(25)
    x = np.where(x == 9, 8, x)  # J -> I
    a, b = pos[x[0::2]], pos[x[1::2]]
    r1, c1, r2, c2 = a // 5, a % 5, b // 5, b % 5
    same_r, same_c = r1 == r2, c1 == c2
    o1 = np.where(same_r, r1 * 5 + (c1 - 1) % 5, np.where(same_c, ((r1 - 1) % 5) * 5 + c1, r1 * 5 + c2))
    o2 = np.where(same_r, r2 * 5 + (c2 - 1) % 5, np.where(same_c, ((r2 - 1) % 5) * 5 + c2, r2 * 5 + c1))
    out = np.empty(len(a) * 2, dtype=np.int64)
    out[0::2], out[1::2] = square[o1], square[o2]
    return out


def _pf_move(sq, rnd):
    """Neighbour of a 5x5 key square: mostly letter swaps, sometimes row / column swaps or a flip."""
    new = sq.copy()
    mv = rnd.random()
    g = new.reshape(5, 5)
    if mv < 0.90:
        i, j = rnd.randrange(25), rnd.randrange(25)
        new[i], new[j] = new[j], new[i]
    elif mv < 0.94:
        i, j = rnd.randrange(5), rnd.randrange(5)
        g[[i, j]] = g[[j, i]]
    elif mv < 0.98:
        i, j = rnd.randrange(5), rnd.randrange(5)
        g[:, [i, j]] = g[:, [j, i]]
    elif mv < 0.99:
        g[:] = g[::-1].copy()
    else:
        g[:] = g[:, ::-1].copy()
    return g.ravel()


def playfair_break(x, sc, crib=None, digraphs=None, restarts=6, steps=30000, start_T=None, seed=5):
    """Simulated annealing over 5x5 squares (coarse-to-fine like the other breakers: the smooth
    search model drives the walk, the full model picks among the restart winners). Temperature is
    on the TOTAL log-probability scale and falls linearly; each restart after the first starts
    from the best square so far, perturbed."""
    if sc.a.m != 26:
        raise ValueError("Playfair needs the 26-letter alphabet")
    x = np.asarray(x, dtype=np.int64)
    if len(x) % 2:
        x = x[:-1]
    n = len(x)
    rnd = random.Random(seed)
    cons = list((digraphs or {}).items())
    f = _search_fn(sc)
    T0 = start_T if start_T is not None else 0.012 * n  # tuned on calibration texts (0.006 / 0.012 / 0.08 x n)

    def score(sq):
        p = playfair_decrypt_fast(x, sq)
        s = f(p) * n
        if cons:
            bad = sum(1 for (c, pl) in cons if not np.array_equal(
                playfair_decrypt_fast(np.array(c), sq), np.array(pl)))
            s -= 0.5 * n * bad / max(1, len(cons))
        return s, p

    finals = []
    glob_best = None
    for r in range(restarts):
        if glob_best is None or r % 2 == 0:
            sq = _PF_IDX.copy()
            rnd.shuffle(sq)
        else:
            sq = glob_best[2].copy()
            for _ in range(6):
                sq = _pf_move(sq, rnd)
        cur, p = score(sq)
        best = (cur, p, sq.copy())
        for t in range(steps):
            T = T0 * (1 - t / steps) + 0.05
            new = _pf_move(sq, rnd)
            s, p2 = score(new)
            if s >= cur or rnd.random() < math.exp((s - cur) / T):
                sq, cur = new, s
                if s > best[0]:
                    best = (s, p2, new.copy())
        finals.append((best[0] / n, best[1], best[2], 0.0))
        if glob_best is None or best[0] > glob_best[0]:
            glob_best = best
    s, p, sq = _best_full(finals, sc, crib, top=restarts)
    return Solution("playfair", p, "".join(chr(65 + int(v)) for v in sq), s)


def _uses_full(sc) -> bool:
    return bool(getattr(sc, "use_dict", False) or getattr(sc, "use_morph", False))


def polish_substitution(x, sol: Solution, sc, fixed=None, max_passes=4) -> Solution:
    """Steepest-ascent on the FULL score (LM + dictionary + morphology) over decryption-table
    swaps: lets word-level evidence fix letters the n-gram search left wrong."""
    if not _uses_full(sc):
        return sol
    d = sol.extra["decrypt_table"].copy()
    present = [int(c) for c in np.unique(x) if not fixed or int(c) not in fixed]
    others = [c for c in range(sc.a.m) if not fixed or c not in fixed]
    cur = sc.full(d[x])
    for _ in range(max_passes):
        best = (cur, None)
        for a in present:
            for b in others:
                if a >= b and b in present:
                    continue
                d[a], d[b] = d[b], d[a]
                s = sc.full(d[x])
                if s > best[0] + 1e-9:
                    best = (s, (a, b))
                d[a], d[b] = d[b], d[a]
        if best[1] is None:
            break
        a, b = best[1]
        d[a], d[b] = d[b], d[a]
        cur = best[0]
    enc = np.empty(sc.a.m, dtype=np.int64)
    enc[d] = np.arange(sc.a.m)
    return Solution("substitution", d[x], enc, cur, {"decrypt_table": d})


def polish_periodic(x, sol: Solution, sc, ctype, fixed_cols=None, max_passes=2) -> Solution:
    if not _uses_full(sc) or sol.key is None:
        return sol
    m, key = sc.a.m, np.array(sol.key, dtype=np.int64)
    if ctype in ("vigenere", "beaufort"):
        key = np.resize(key, len(key))  # already shortest period
    L = len(key)
    dec = lambda k: ciphers.decrypt(x, ctype, k, m)
    cur = sc.full(dec(key))
    for _ in range(max_passes):
        changed = False
        for r in range(L):
            if fixed_cols and r in fixed_cols:
                continue
            keep = key[r]
            for k in range(m):
                if k == keep:
                    continue
                key[r] = k
                s = sc.full(dec(key))
                if s > cur + 1e-9:
                    cur, keep, changed = s, k, True
            key[r] = keep
        if not changed:
            break
    return Solution(ctype, dec(key), key, cur)


def plain_break(x, sc, crib=None):
    return Solution("plain", np.asarray(x), None, sc.full(x))


BREAKERS = {"plain": plain_break, "caesar": caesar_break, "affine": affine_break,
            "vigenere": vigenere_break, "beaufort": beaufort_break, "autokey": autokey_break,
            "substitution": substitution_break, "transposition": transposition_break,
            "playfair": playfair_break}

# parameter bits per type for model selection across types (key-space description length)
TYPE_BITS = {"plain": 0.0, "caesar": 4.7, "affine": 8.3, "transposition": 9.5, "vigenere": 28.0,
             "beaufort": 28.0, "autokey": 28.0, "substitution": 88.4, "playfair": 84.0}


def break_as(x, ctype, sc, crib=None, polish=True, **kw) -> Solution:
    if not ciphers.supported(ctype, sc.a.m):
        return Solution(ctype, np.asarray(x), None, -math.inf)
    x = np.asarray(x, dtype=np.int64)
    sol = BREAKERS[ctype](x, sc, crib=crib, **kw)
    if polish and ctype == "substitution":
        sol = polish_substitution(x, sol, sc, fixed=kw.get("fixed"))
    elif polish and ctype in ciphers.POLY:
        sol = polish_periodic(x, sol, sc, ctype, fixed_cols=kw.get("fixed_cols"))
    return sol


def accuracy(pred, truth) -> float:
    pred, truth = np.asarray(pred), np.asarray(truth)
    if len(truth) == 0:
        return 0.0
    k = min(len(pred), len(truth))
    return float((pred[:k] == truth[:k]).sum() / len(truth))


def solve(x, sc, probs: dict | None = None, top_types: int = 3, crib=None) -> dict:
    """Try the classifier's most likely types (plus all monoalphabetic ones when any of them is
    likely, since they share statistics) and pick the solution with the best penalised score."""
    x = np.asarray(x, dtype=np.int64)
    types = list(probs)[:top_types] if probs else list(BREAKERS)
    if any(t in ciphers.MONO for t in types):
        types += [t for t in ciphers.MONO if t not in types]
    sols = []
    for t in types:
        if not ciphers.supported(t, sc.a.m):
            continue
        s = break_as(x, t, sc, crib=crib)
        sols.append((s.score - _penalty(TYPE_BITS[t], len(x)), s))
    sols.sort(key=lambda z: -z[0])
    best = sols[0][1]
    return {"type": best.ctype, "solution": best,
            "ranking": [(s.ctype, round(v, 4)) for v, s in sols]}
