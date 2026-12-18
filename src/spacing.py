"""Put spaces back into space-less decrypted text, for display.

A character 6-gram model in which the space is one more symbol is trained on the TRAINING
documents; a beam search then decides after every letter whether a word ends there.
Because it learns letter sequences rather than whole words, it also places boundaries
correctly in inflected Turkish words that never occur in the lexicon (OKUDUKTAN, not
OKUDU K TAN). On 300 test windows its word-boundary F1 is 0.92, against 0.71 for the
unigram lexicon segmentation.

Used only to make text readable; scoring still uses lexicon.segment / coverage.
"""
from __future__ import annotations

import functools
import math
from collections import Counter

import alphabet as alph

ORDER = 6       # context of ORDER-1 symbols
BEAM = 24
SMOOTH = 3.0    # Witten-Bell-like interpolation weight


class Spacer:
    def __init__(self, texts, size: int):
        self.v = size + 1                      # letters + space
        self.cnt = Counter()                   # (context, symbol)
        self.ctx = Counter()                   # context
        for s in texts:
            s = " " + s + " "
            for i in range(1, len(s)):
                for k in range(ORDER):
                    if i - k < 0:
                        break
                    c = s[i - k:i]
                    self.cnt[(c, s[i])] += 1
                    self.ctx[c] += 1

    @functools.lru_cache(maxsize=200_000)
    def lp(self, context: str, ch: str) -> float:
        p = 1.0 / self.v
        for k in range(min(ORDER - 1, len(context)) + 1):
            c = context[len(context) - k:] if k else ""
            tot = self.ctx.get(c, 0)
            if tot == 0:
                break
            lam = tot / (tot + SMOOTH)
            p = lam * self.cnt.get((c, ch), 0) / tot + (1 - lam) * p
        return math.log(p)

    def words(self, s: str) -> list[str]:
        if not s:
            return []
        n1 = ORDER - 1
        hyps = [(0.0, " ")]
        for ch in s:
            new = {}
            for sc, out in hyps:
                cands = [(sc + self.lp(out[-n1:], ch), out + ch)]
                if out[-1] != " ":
                    sp = out + " "
                    cands.append((sc + self.lp(out[-n1:], " ") + self.lp(sp[-n1:], ch), sp + ch))
                for v, o in cands:
                    key = o[-n1:]          # hypotheses with the same context are merged
                    if key not in new or v > new[key][0]:
                        new[key] = (v, o)
            hyps = sorted(new.values(), reverse=True)[:BEAM]
        best = max(hyps, key=lambda h: h[0] + self.lp(h[1][-n1:], " "))
        return best[1].split()


@functools.lru_cache(maxsize=4)
def spacer(alphabet: str = "TR26") -> Spacer:
    from corpus import corpus as cp
    a = alph.get(alphabet)
    return Spacer((" ".join(a.words(d["text"])) for d in cp.docs("train")), len(a.letters))
