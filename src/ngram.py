"""Character n-gram language models with interpolated Kneser-Ney smoothing (v2 baseline).

Trained ONLY on the training documents of the v2 corpus (corpus/corpus.py), separately for every
alphabet (TR26 / TR29) and order (3, 4, 5). N-grams never cross document boundaries.

Smoothing (interpolated Kneser-Ney, Chen & Goodman 1998, one discount per order):
  P_N(w|h)  = max(c(hw) - D_N, 0)/c(h.) + D_N * N1+(h.)/c(h.) * P_{N-1}(w|h')
  lower orders use continuation counts N1+(.hw) (number of distinct left contexts) instead of c,
  the unigram level is interpolated with the uniform distribution. D_k = n1 / (n1 + 2 n2).

The full conditional table |A|^N is stored densely as float32 log-probabilities, so scoring a text
is one vectorised lookup (TR29 5-gram: 20.5 M entries, 82 MB; cached in data/cache/).
"""
from __future__ import annotations

import functools
import hashlib
import math
import os

import numpy as np

import alphabet as alph

FOLDER = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(FOLDER, "data", "cache")


def _ngram_index(x: np.ndarray, n: int, m: int) -> np.ndarray:
    L = len(x) - n + 1
    if L <= 0:
        return np.zeros(0, dtype=np.int64)
    idx = np.zeros(L, dtype=np.int64)
    for j in range(n):
        idx = idx * m + x[j:j + L]
    return idx


def _discount(counts: np.ndarray) -> float:
    n1 = int(np.count_nonzero(counts == 1))
    n2 = int(np.count_nonzero(counts == 2))
    if n1 == 0:
        return 0.5
    return float(min(0.95, max(0.05, n1 / (n1 + 2 * n2))))


class KNModel:
    """Interpolated Kneser-Ney character model of order N over an alphabet."""

    def __init__(self, sequences: list[np.ndarray] | None, m: int, order: int = 5, tables=None):
        self.m, self.order = m, order
        if tables is not None:
            self.log = tables
        else:
            self.log = self._train(sequences)
        self.letter_prob = np.exp(self.log[0])

    # -- training ---------------------------------------------------------
    def _train(self, seqs):
        m, N = self.m, self.order
        counts = {}
        for n in range(1, N + 1):
            idx = np.concatenate([_ngram_index(s, n, m) for s in seqs if len(s) >= n])
            counts[n] = np.bincount(idx, minlength=m ** n).astype(np.float64)
        logs = []
        # unigram: continuation counts (distinct left neighbours), interpolated with uniform
        cc1 = (counts[2].reshape(m, m) > 0).sum(axis=0).astype(np.float64) if N >= 2 else counts[1]
        D = _discount(cc1)
        S = cc1.sum()
        p_prev = np.maximum(cc1 - D, 0) / S + D * np.count_nonzero(cc1) / S / m
        logs.append(np.log(p_prev).astype(np.float32))
        for k in range(2, N + 1):
            if k == N:
                A = counts[k]
            else:  # continuation counts N1+(. h w)
                A = (counts[k + 1].reshape(m, m ** k) > 0).sum(axis=0).astype(np.float64)
            D = _discount(A[A > 0])
            A = A.reshape(m ** (k - 1), m)
            S = A.sum(axis=1, keepdims=True)
            nonzero = (A > 0).sum(axis=1, keepdims=True)
            lower = np.tile(p_prev.reshape(m ** (k - 2), m), (m, 1)) if k > 2 else np.tile(p_prev, (m, 1))
            with np.errstate(divide="ignore", invalid="ignore"):
                p = np.where(S > 0, np.maximum(A - D, 0) / np.where(S > 0, S, 1)
                             + D * nonzero / np.where(S > 0, S, 1) * lower, lower)
            p_prev = p.ravel()
            logs.append(np.log(p_prev).astype(np.float32))
            del A, lower, p
        return logs

    # -- scoring ----------------------------------------------------------
    def position_logprobs(self, x: np.ndarray) -> np.ndarray:
        """log P(x_i | previous N-1 letters) for every position (shorter context at the start)."""
        x = np.asarray(x, dtype=np.int64)
        n = len(x)
        out = np.empty(n, dtype=np.float64)
        N, m = self.order, self.m
        for i in range(min(N - 1, n)):  # first letters: lower orders
            k = i + 1
            idx = 0
            for j in range(k):
                idx = idx * m + int(x[j])
            out[i] = self.log[k - 1][idx]
        if n >= N:
            out[N - 1:] = self.log[N - 1][_ngram_index(x, N, m)]
        return out

    def score(self, x: np.ndarray) -> float:
        """Average log-probability per letter (natural log; higher = more language-like)."""
        x = np.asarray(x, dtype=np.int64)
        n = len(x)
        if n == 0:
            return -math.inf
        if n < self.order:
            return float(self.position_logprobs(x).mean())
        body = self.log[self.order - 1][_ngram_index(x, self.order, self.m)]
        head = self.position_logprobs(x[:self.order - 1]) if self.order > 1 else np.zeros(0)
        return float((body.sum() + head.sum()) / n)

    def score_fast(self, x: np.ndarray) -> float:
        """Mean of the full-order terms only (inner loop of the searches)."""
        return float(self.log[self.order - 1][_ngram_index(x, self.order, self.m)].mean())

    def cross_entropy_bits(self, sequences: list[np.ndarray]) -> float:
        tot, n = 0.0, 0
        for s in sequences:
            if len(s):
                tot += float(self.position_logprobs(s).sum())
                n += len(s)
        return -tot / n / math.log(2)


# ------------------------------------------------------------------ cached access

def _train_sequences(a: alph.Alphabet, split: str = "train"):
    from corpus import corpus as cp
    return [a.to_numbers(t, cleaned=True) for _, _, t in cp.cleaned(split, a.name)]


def _cache_key(a: alph.Alphabet, order: int) -> str:
    from corpus import corpus as cp
    h = hashlib.sha1(("|".join(sorted(cp.splits()["train"]))).encode()).hexdigest()[:10]
    return os.path.join(CACHE, f"kn_{a.name}_{order}_{h}.npz")


@functools.lru_cache(maxsize=8)
def model(alphabet: str = "TR26", order: int = 5) -> KNModel:
    a = alph.get(alphabet)
    path = _cache_key(a, order)
    if os.path.exists(path):
        z = np.load(path)
        return KNModel(None, a.m, order, tables=[z[f"o{k}"] for k in range(1, order + 1)])
    lm = KNModel(_train_sequences(a), a.m, order)
    os.makedirs(CACHE, exist_ok=True)
    np.savez(path, **{f"o{k}": t for k, t in enumerate(lm.log, start=1)})
    return lm


class LegacyTrigram:
    """Adapter: the original trigram model (language_model.py, old 15 KB corpus) with the KNModel
    interface, used as the 'old baseline' arm of the ablation (TR26 only)."""

    def __init__(self):
        import language_model
        self._lm = language_model.model()
        self.m, self.order = 26, 3
        self.log = [self._lm.log1.astype(np.float32), None, self._lm.log3.astype(np.float32)]
        self.letter_prob = self._lm.letter_prob

    def position_logprobs(self, x):
        x = np.asarray(x, dtype=np.int64)
        out = np.full(len(x), float(self._lm.log1[x].mean()) if len(x) else 0.0)
        if len(x) >= 3:
            out[2:] = self._lm.log3[_ngram_index(x, 3, 26)]
        if len(x):
            out[:2] = self._lm.log1[x[:2]]
        return out

    def score(self, x):
        return self._lm.score(np.asarray(x, dtype=np.int64))

    def score_fast(self, x):
        return float(self._lm.log3[_ngram_index(np.asarray(x, dtype=np.int64), 3, 26)].mean())


class SmoothSearchModel:
    """Search-only trigram: Jelinek-Mercer mixture 0.6*P_KN(c|ab) + 0.3*P_KN(c|b) + 0.1*P(c) of the
    corpus KN model. Flatter than KN alone, so local search does not get stuck (coarse stage)."""

    def __init__(self, kn: KNModel, l3=0.6, l2=0.3, l1=0.1):
        m = kn.m
        p1 = np.exp(kn.log[0].astype(np.float64))
        p2 = np.exp(kn.log[1].astype(np.float64)).reshape(m, m)
        p3 = np.exp(kn.log[2].astype(np.float64)).reshape(m * m, m)
        mix = l3 * p3 + l2 * np.tile(p2, (m, 1)) + l1 * p1[None, :]
        self.m, self.order = m, 3
        self.log = [np.log(p1).astype(np.float32), np.log(p2).ravel().astype(np.float32),
                    np.log(mix).ravel().astype(np.float32)]
        self.letter_prob = p1

    def score_fast(self, x):
        return float(self.log[2][_ngram_index(np.asarray(x, dtype=np.int64), 3, self.m)].mean())

    def score(self, x):
        x = np.asarray(x, dtype=np.int64)
        return self.score_fast(x) if len(x) >= 3 else float(self.log[0][x].mean()) if len(x) else -math.inf


@functools.lru_cache(maxsize=4)
def search_model(alphabet: str = "TR26") -> SmoothSearchModel:
    return SmoothSearchModel(model(alphabet, 3))


def get_lm(spec: str, alphabet: str = "TR26"):
    """'legacy3' (old trigram, old corpus) or 'kn3' / 'kn4' / 'kn5'."""
    if spec == "legacy3":
        if alph.get(alphabet).m != 26:
            raise ValueError("the legacy trigram exists only for TR26")
        return LegacyTrigram()
    return model(alphabet, int(spec[-1]))
