"""Turkish trigram language model (ASCII-folded A-Z, no spaces).

Corpus: data/turkish_corpus.txt, split three ways: training (model + classifier),
calibration (confidence threshold only) and test (the last TEST_PARAGRAPHS; experiments
only). The test text is never used for training or tuning.

Probability is a linear mixture of trigram / bigram / unigram counts
(Jelinek-Mercer smoothing): P(c|ab) = l3*P3 + l2*P2 + l1*P1.
"""
import math
import os

import numpy as np

import classic

FOLDER = os.path.dirname(os.path.abspath(__file__))
CORPUS = os.path.join(FOLDER, "data", "legacy", "turkish_corpus.txt")
TEST_PARAGRAPHS = 7
# Paragraphs just before the test ones: used ONLY to calibrate the confidence threshold.
# Neither the model nor the classifier sees them, and the test text is never used for tuning.
CALIBRATION_PARAGRAPHS = 5
L3, L2, L1 = 0.6, 0.3, 0.1


def paragraphs():
    with open(CORPUS, encoding="utf-8") as f:
        return [p.strip() for p in f.read().split("\n\n") if p.strip()]


def training_text() -> str:
    return classic.clean(" ".join(paragraphs()[:-(TEST_PARAGRAPHS + CALIBRATION_PARAGRAPHS)]))


def calibration_text() -> str:
    return classic.clean(" ".join(paragraphs()[-(TEST_PARAGRAPHS + CALIBRATION_PARAGRAPHS):-TEST_PARAGRAPHS]))


def test_text() -> str:
    return classic.clean(" ".join(paragraphs()[-TEST_PARAGRAPHS:]))


def to_numbers(text: str) -> np.ndarray:
    """Convert A-Z text to a 0-25 integer array."""
    return np.frombuffer(classic.clean(text).encode("ascii"), dtype=np.uint8).astype(np.int64) - 65


class TrigramModel:
    def __init__(self, text: str):
        x = to_numbers(text)
        c1 = np.bincount(x, minlength=26).astype(float) + 0.5
        c2 = np.bincount(x[:-1] * 26 + x[1:], minlength=676).astype(float) + 0.1
        c3 = np.bincount(x[:-2] * 676 + x[1:-1] * 26 + x[2:], minlength=17576).astype(float) + 0.01
        p1 = c1 / c1.sum()
        p2 = c2.reshape(26, 26) / c2.reshape(26, 26).sum(axis=1, keepdims=True)    # P(b|a)
        p3 = c3.reshape(676, 26) / c3.reshape(676, 26).sum(axis=1, keepdims=True)  # P(c|ab)
        # log P(c|ab) for each (a,b,c), flat array: index a*676 + b*26 + c
        mixture = L3 * p3 + L2 * np.tile(p2, (26, 1)) + L1 * p1[None, :]
        self.log3 = np.log(mixture).ravel()
        self.log1 = np.log(p1)
        self.letter_prob = p1  # unigram, used in frequency analysis

    def score(self, x: np.ndarray) -> float:
        """Average log-probability per letter (higher = more language-like)."""
        if len(x) < 3:
            return float(self.log1[x].mean()) if len(x) else -math.inf
        return float(self.log3[x[:-2] * 676 + x[1:-1] * 26 + x[2:]].mean())

    def score_text(self, text: str) -> float:
        return self.score(to_numbers(text))


_model = None


def model() -> TrigramModel:
    global _model
    if _model is None:
        _model = TrigramModel(training_text())
    return _model
