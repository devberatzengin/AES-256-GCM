"""Split space-less decrypted text into Turkish words (word segmentation).

Classic cipher breakers return space-less uppercase text (ORNEGINBUGUNHAVAGUZEL).
This module uses word frequencies from the corpus and dynamic programming (Viterbi)
to split the text into the most likely word sequence, so the output is readable.
"""
import math
import os
import re
from collections import Counter

import classic

FOLDER = os.path.dirname(os.path.abspath(__file__))
CORPUS = os.path.join(FOLDER, "data", "legacy", "turkish_corpus.txt")

_vocab = None
_log_total = 0.0
_longest = 0


def _load():
    global _vocab, _log_total, _longest
    if _vocab is not None:
        return
    with open(CORPUS, encoding="utf-8") as f:
        text = f.read()
    words = re.findall(r"[a-zçğıöşü]+", text.lower())
    # Fold to ASCII (breakers produce A-Z), uppercase
    counts = Counter(classic.clean(w) for w in words if w)
    counts.pop("", None)
    _vocab = dict(counts)
    _log_total = math.log(sum(_vocab.values()))
    _longest = max(len(w) for w in _vocab)


def _word_score(w: str) -> float:
    # Known word: log probability. Unknown: low probability penalized by length.
    if w in _vocab:
        return math.log(_vocab[w]) - _log_total
    return math.log(0.01) - _log_total - 3 * len(w)


def split(text: str) -> str:
    """Turn space-less A-Z text into a space-separated word sequence."""
    _load()
    m = classic.clean(text)
    n = len(m)
    if n == 0:
        return ""
    # best[i] = (total score, start of last word) for m[:i]
    best = [(-math.inf, 0)] * (n + 1)
    best[0] = (0.0, 0)
    for i in range(1, n + 1):
        for j in range(max(0, i - _longest), i):
            score = best[j][0] + _word_score(m[j:i])
            if score > best[i][0]:
                best[i] = (score, j)
    # backtrace
    words, i = [], n
    while i > 0:
        j = best[i][1]
        words.append(m[j:i])
        i = j
    return " ".join(reversed(words)).lower()
