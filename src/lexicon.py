"""Turkish word lexicon from the v2 TRAINING documents, per alphabet, with Viterbi segmentation.

segment(text)  -> best split of space-less text into words (unknown words penalised by length)
coverage(text) -> share of letters that fall into known words of >= 2 letters (dictionary score)
"""
from __future__ import annotations

import functools
import math
from collections import Counter

import alphabet as alph

MAX_WORD = 18
MIN_COUNT = 2


class Lexicon:
    def __init__(self, counts: Counter, alphabet: str = "TR26"):
        self.alphabet = alphabet
        self.counts = {w: c for w, c in counts.items() if c >= MIN_COUNT or len(w) <= 3}
        total = sum(self.counts.values()) or 1
        self.logp = {w: math.log(c / total) for w, c in self.counts.items()}
        self.unk_base = math.log(0.5 / total)
        self.longest = min(MAX_WORD, max((len(w) for w in self.counts), default=1))

    def _unk(self, n: int) -> float:
        return self.unk_base - 2.5 * n

    def segment(self, s: str) -> list[str]:
        n = len(s)
        if n == 0:
            return []
        best = [(-math.inf, 0)] * (n + 1)
        best[0] = (0.0, 0)
        logp, unk = self.logp, self._unk
        for i in range(1, n + 1):
            bi = best[i]
            for j in range(max(0, i - self.longest), i):
                w = s[j:i]
                sc = best[j][0] + logp.get(w, unk(i - j) if i - j <= 4 else -math.inf)
                if sc > bi[0]:
                    bi = (sc, j)
            if bi[0] == -math.inf:  # unreachable: take a single unknown letter
                bi = (best[i - 1][0] + unk(1), i - 1)
            best[i] = bi
        words, i = [], n
        while i > 0:
            j = best[i][1]
            words.append(s[j:i])
            i = j
        return words[::-1]

    def coverage(self, s: str) -> float:
        if not s:
            return 0.0
        known = sum(len(w) for w in self.segment(s) if len(w) >= 2 and w in self.counts)
        return known / len(s)

    def readable(self, s: str) -> str:
        """Display form: spaces placed by the character model in spacing.py."""
        import spacing
        text = " ".join(spacing.spacer(self.alphabet).words(s))
        if self.alphabet == "TR29":  # Turkish lower case: I -> ı, İ -> i
            text = text.replace("I", "ı").replace("İ", "i")
        return text.lower()


@functools.lru_cache(maxsize=4)
def lexicon(alphabet: str = "TR26") -> Lexicon:
    from corpus import corpus as cp
    a = alph.get(alphabet)
    c = Counter()
    for d in cp.docs("train"):
        c.update(a.words(d["text"]))
    return Lexicon(c, a.name)
